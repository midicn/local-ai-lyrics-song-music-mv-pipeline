# -*- coding: utf-8 -*-
"""
lyric_check.py — 人声曲目的本地歌词完整度检查与逐句时间对齐（QA 门禁 / MV 字幕来源）。

为什么需要：
  仅靠声学代理评分无法发现“模型漏唱/跳过段落/截断歌词”，也无法给 MV 字幕提供真实演唱时间。
  本脚本用本地 faster-whisper（CPU int8，无任何在线 API）转写 master.wav，再用拼音序列匹配
  把 ASR 结果对齐回 lyrics/lyrics.txt 的每一行，得到：
    - 每行是否被唱到（matched / frac / start_s / end_s）
    - 整首歌的歌词行覆盖率 coverage 与 token 覆盖率
    - gate_pass（全部歌词行 100% 被唱到）作为 best-pick / 发布门禁
    - 供 MV 使用的逐句字幕时间轴（只展示实际唱到的行，绝不显示未唱歌词）

依赖（仅本地工具，不属于 4 个生成模型池）：
  pip install faster-whisper pypinyin zhconv
  本地模型：Systran/faster-whisper-small（默认 C:\\comfyui-models\\faster-whisper\\small，
            可用环境变量 STUDIO_ASR_MODEL 覆盖）

产物：
  themes/<category_slug>/<tid>/review/lyric-check.json
用法：
  python lyric_check.py --theme 4-01 [--force]
  python lyric_check.py --all [--force]
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import time
from pathlib import Path

import numpy as np

import studio_common as sc

ASR_MODEL_DIR = os.environ.get("STUDIO_ASR_MODEL", r"C:\comfyui-models\faster-whisper\small")
ASR_MODEL_NAME = "faster-whisper-small"
ASR_PROMPT = None  # 不给初始提示词：歌唱音频下提示词容易被回显或压制后半段转写
ASR_SR = 16000
GATE_THRESHOLD = 1.0
LINE_MATCH_FRAC = 0.45
CACHE_SCHEMA = "music-studio-lyric-check/v1"

_MODEL = None


def _get_model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        if not Path(ASR_MODEL_DIR).exists():
            raise RuntimeError(
                f"未找到本地 ASR 模型目录：{ASR_MODEL_DIR}；请把 faster-whisper-small 放到该目录，"
                "或用环境变量 STUDIO_ASR_MODEL 指向本地模型。"
            )
        _MODEL = WhisperModel(ASR_MODEL_DIR, device="cpu", compute_type="int8", cpu_threads=8)
    return _MODEL


def _load_audio_16k(wav_path):
    raw = subprocess.check_output(
        [sc.FFMPEG, "-v", "error", "-i", str(wav_path), "-f", "s16le", "-ac", "1", "-ar", str(ASR_SR), "-"],
        timeout=180,
    )
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def parse_lyric_lines(lyrics_path):
    """读取歌词正文行：去掉 [Verse] 等结构标签与 (乐器提示) 行。"""
    lines = []
    for raw in Path(lyrics_path).read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("["):
            continue
        if s.startswith("(") and s.endswith(")"):
            continue
        if s.startswith("（") and s.endswith("）"):
            continue
        lines.append(s)
    return lines


def pinyin_tokens(text):
    """中文转无声调拼音 token；非中文连续字母数字保留为小写 token；忽略标点。"""
    from pypinyin import lazy_pinyin
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]+", " ", text or "")
    out = []
    for chunk in re.findall(r"[\u4e00-\u9fff]+|[A-Za-z0-9]+", s):
        if re.match(r"[\u4e00-\u9fff]", chunk):
            out.extend(lazy_pinyin(chunk))
        else:
            out.append(chunk.lower())
    return out


def _transcribe_tokens(wav_path, hint=None):
    """分段（30s 窗 + 5s 重叠）本地 ASR：避免整曲一次解码时 Whisper 在歌声上出现长段重复/跳段。

    hint 传入本主题歌词正文时，作为初始提示词帮助识别同音字/漏词；分段解码避免整段提示词被回显。
    """
    audio = _load_audio_16k(wav_path)
    model = _get_model()
    total_s = len(audio) / ASR_SR
    chunk_s, overlap_s, step_s = 30.0, 5.0, 25.0
    starts = []
    t = 0.0
    while t < max(total_s, 0.1):
        starts.append(t)
        if t + chunk_s >= total_s:
            break
        t += step_s
    raw_tokens = []
    text_parts = []
    for st in starts:
        en = min(total_s, st + chunk_s)
        seg_audio = audio[int(st * ASR_SR): int(en * ASR_SR)]
        segments, _info = model.transcribe(
            seg_audio,
            language="zh",
            beam_size=5,
            word_timestamps=True,
            condition_on_previous_text=False,
            vad_filter=False,
            initial_prompt=(hint if hint is not None else ASR_PROMPT),
        )
        for seg in segments:
            txt = seg.text.strip()
            if txt:
                text_parts.append(txt)
            for w in (seg.words or []):
                word = (w.word or "").strip()
                if not word:
                    continue
                pts = pinyin_tokens(word)
                if not pts:
                    continue
                n = len(pts)
                w_start = st + float(w.start)
                w_end = st + float(w.end)
                dur = max(0.0, w_end - w_start)
                for k, p in enumerate(pts):
                    raw_tokens.append({
                        "p": p,
                        "start": w_start + dur * k / n,
                        "end": w_start + dur * (k + 1) / n,
                        "word": word,
                    })
    # 重叠区去重：按时间排序，时间相近且拼音 token 相同的视为同一词
    raw_tokens.sort(key=lambda x: (x["start"], x["end"], x["p"]))
    tokens = []
    recent = []
    for tok in raw_tokens:
        dup = False
        for r in recent:
            if abs(r["start"] - tok["start"]) < 0.35 and r["p"] == tok["p"]:
                dup = True
                break
        recent.append(tok)
        if len(recent) > 40:
            recent.pop(0)
        if not dup:
            tokens.append(tok)
    return tokens, "".join(text_parts), float(total_s)


def _candidate_matches(q_chars, atoks):
    """为一个歌词行的拼音字母串在 ASR 拼音流里找局部匹配候选。

    用字母级相似度而非整音节相等，容忍歌声 ASR 的近似音（如 chui/zhui、qing/jing、Wan Feng 碎片）。
    返回 [(start_tok, end_tok, score, idxs)]；score = 按序命中的字母数 / 歌词拼音字母数（上限 1）。
    """
    nq = len(q_chars)
    if nq == 0 or not atoks:
        return []
    # 拼接 ASR 拼音字母流，并记录每个字母所属 token
    asr_chars, char_tok = [], []
    tok_char_start = []
    for ti, tok in enumerate(atoks):
        tok_char_start.append(len(asr_chars))
        for ch in tok["p"]:
            asr_chars.append(ch)
            char_tok.append(ti)
    asr_chars = "".join(asr_chars)
    if not asr_chars:
        return []
    N = len(atoks)
    Lchars = max(nq, int(round(nq * 1.30)) + 4)
    out = []
    seen = set()
    for j in range(N):
        cs = tok_char_start[j]
        if cs >= len(asr_chars):
            break
        ce = min(len(asr_chars), cs + Lchars)
        win = asr_chars[cs:ce]
        sm = difflib.SequenceMatcher(None, q_chars, win, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
        if not blocks:
            continue
        matched = sum(b.size for b in blocks)
        score = min(1.0, matched / nq)
        if score < 0.25:
            continue
        tids = []
        for b in blocks:
            for off in range(b.size):
                pos = cs + b.b + off
                if pos < len(char_tok):
                    tids.append(char_tok[pos])
        if not tids:
            continue
        s_tok, e_tok = min(tids), max(tids) + 1
        key = (s_tok, e_tok, round(score, 2))
        if key in seen:
            continue
        seen.add(key)
        out.append((s_tok, e_tok, float(score), sorted(set(tids))))
    return out


def _align_lines_dp(lines, atoks):
    """单调区间 DP：在 ASR token 流中按顺序为歌词行选择互不重叠的最佳匹配片段。

    好处：重复的副歌行会依次对齐到各自出现位置；被模型漏唱的行允许跳过而不拖累后续行。
    返回每行 {matched, frac, start_s, end_s}。
    """
    P = ["".join(pinyin_tokens(t)) for t in lines]
    N = len(atoks)
    if N == 0:
        return [{"matched": False, "frac": 0.0, "start_s": None, "end_s": None} for _ in lines]
    dp_prev = [0.0] * (N + 1)
    choices = []  # choices[i][end_pos] = ("skip", prev_pos, None) | ("match", prev_pos, cand)
    for i, q in enumerate(P):
        pref_val, pref_arg = [0.0] * (N + 1), [0] * (N + 1)
        bestv, besta = -1.0, 0
        for p in range(N + 1):
            if dp_prev[p] > bestv:
                bestv, besta = dp_prev[p], p
            pref_val[p], pref_arg[p] = bestv, besta
        dp_cur = dp_prev[:]
        ch_cur = [("skip", p, None) for p in range(N + 1)]
        for cand in _candidate_matches(q, atoks):
            s_tok, e_tok, score, idxs = cand
            prev_val = pref_val[s_tok]
            prev_p = pref_arg[s_tok]
            val = prev_val + score
            # 轻微偏好更早的匹配（同分保留先出现）与更完整的匹配
            if val > dp_cur[e_tok] + 1e-9:
                dp_cur[e_tok] = val
                ch_cur[e_tok] = ("match", prev_p, (idxs, score))
        choices.append(ch_cur)
        dp_prev = dp_cur
    # 回溯
    end_p = max(range(N + 1), key=lambda p: dp_prev[p])
    picked = [None] * len(lines)
    p = end_p
    for i in range(len(lines) - 1, -1, -1):
        kind, prev_p, payload = choices[i][p]
        if kind == "match":
            idxs, score = payload
            picked[i] = (idxs, score)
        p = prev_p
    results = []
    for txt, pick in zip(lines, picked):
        if not pick:
            results.append({"matched": False, "frac": 0.0, "start_s": None, "end_s": None})
            continue
        idxs, score = pick
        st = round(min(atoks[k]["start"] for k in idxs), 2)
        en = round(max(atoks[k]["end"] for k in idxs), 2)
        results.append({
            "matched": bool(score >= LINE_MATCH_FRAC),
            "frac": round(float(score), 2),
            "start_s": st,
            "end_s": en,
        })
    return results


def check_model(theme_dir, model_slug, lines):
    wav = Path(theme_dir) / "models" / model_slug / "master.wav"
    if not wav.exists():
        return {"model_id": model_slug, "status": "missing", "gate_pass": False, "coverage": 0.0}
    t0 = time.time()
    atoks, asr_text, asr_dur = _transcribe_tokens(wav)
    aligned = _align_lines_dp(lines, atoks)
    results = []
    n_matched_lines = 0
    for li, (txt, a) in enumerate(zip(lines, aligned)):
        if a.get("matched"):
            n_matched_lines += 1
        results.append({
            "line": li + 1,
            "text": txt,
            "matched": bool(a.get("matched")),
            "frac": round(float(a.get("frac") or 0.0), 2),
            "start_s": a.get("start_s"),
            "end_s": a.get("end_s"),
        })
    total = len(lines)
    coverage = round(n_matched_lines / total, 4) if total else 0.0
    token_cov = round(sum(r["frac"] for r in results) / total, 4) if total else 0.0
    gate = bool(total > 0 and coverage >= GATE_THRESHOLD)
    return {
        "model_id": model_slug,
        "model_name": sc.model_display_name(model_slug),
        "status": "checked",
        "wav_mtime": round(wav.stat().st_mtime, 3),
        "wav_size": wav.stat().st_size,
        "lines_total": total,
        "lines_matched": n_matched_lines,
        "coverage": coverage,
        "token_coverage": token_cov,
        "gate_threshold": GATE_THRESHOLD,
        "gate_pass": gate,
        "missing_lines": [r["line"] for r in results if not r["matched"]],
        "lines": results,
        "asr_duration_s": round(asr_dur, 2),
        "asr_text": asr_text[:4000],
        "elapsed_s": round(time.time() - t0, 1),
    }


def find_theme_dir(tid):
    tax = sc.load_json(sc.STUDIO / "taxonomy" / "themes.json")
    entry = next((t for t in tax.get("themes", []) if t.get("id") == tid), None)
    if not entry:
        raise KeyError(f"theme not found in taxonomy: {tid}")
    return sc.STUDIO / "themes" / entry["category_slug"] / tid


def check_theme(tid, force=False, models=None):
    """检查一个主题的所有（或指定）模型；带 wav 指纹缓存。返回 lyric-check.json 内容。"""
    tdir = find_theme_dir(tid)
    theme = sc.load_json(tdir / "theme.json")
    if not theme or not theme.get("vocal"):
        return {"schema": CACHE_SCHEMA, "theme_id": tid, "vocal": False, "models": {}}
    out_p = tdir / "review" / "lyric-check.json"
    old = sc.load_json(out_p) if out_p.exists() else {}
    old_models = old.get("models", {}) if isinstance(old, dict) else {}
    lines = parse_lyric_lines(tdir / theme.get("lyrics_file", "lyrics/lyrics.txt"))
    slugs = [sc.resolve_model_slug(m) for m in (models or theme.get("models", []))]
    out_models = {}
    for slug in slugs:
        wav = tdir / "models" / slug / "master.wav"
        cached = old_models.get(slug)
        if (not force) and cached and wav.exists():
            if cached.get("wav_size") == wav.stat().st_size and cached.get("wav_mtime") == round(wav.stat().st_mtime, 3) \
                    and cached.get("lines_total") == len(lines):
                out_models[slug] = cached
                continue
        if not wav.exists():
            out_models[slug] = {"model_id": slug, "model_name": sc.model_display_name(slug),
                                "status": "missing", "gate_pass": False, "coverage": 0.0,
                                "lines_total": len(lines), "lines_matched": 0, "lines": []}
            continue
        res = check_model(tdir, slug, lines)
        out_models[slug] = res
        print(f"[lyric-check] {tid} {slug}: {res['lines_matched']}/{res['lines_total']} "
              f"coverage={res['coverage']:.1%} gate={'PASS' if res['gate_pass'] else 'FAIL'} "
              f"missing={res['missing_lines']}", flush=True)
    payload = {
        "schema": CACHE_SCHEMA,
        "theme_id": tid,
        "theme_title": theme.get("title"),
        "vocal": True,
        "asr_model": ASR_MODEL_NAME,
        "method": "local faster-whisper word timestamps + pinyin token sequence alignment; no online API",
        "gate_threshold": GATE_THRESHOLD,
        "line_match_frac": LINE_MATCH_FRAC,
        "checked_at": sc.now_iso(),
        "models": out_models,
    }
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sc.save_json(out_p, payload)
    return payload


def load_or_check_theme(tid, force=False):
    lc = check_theme(tid, force=force)
    return lc


def align_excerpt(tid, model_slug, start_s, end_s, limit_end_s=None, lyric_check=None):
    """按实际演唱时间返回 [start_s, end_s] 片段内可显示的字幕 cues（只含实际唱到的行）。

    limit_end_s: 片尾卡开始时间；避免字幕与片尾卡重叠。
    """
    model_slug = sc.resolve_model_slug(model_slug)
    lc = lyric_check or check_theme(tid)
    m = (lc.get("models") or {}).get(model_slug)
    if not m or m.get("status") != "checked":
        return []
    start_s, end_s = float(start_s), float(end_s)
    hard_end = float(limit_end_s) if limit_end_s is not None else end_s
    rows = []
    for r in m.get("lines", []):
        if not r.get("matched") or r.get("start_s") is None or r.get("end_s") is None:
            continue
        ls, le = float(r["start_s"]), float(r["end_s"])
        if le <= start_s + 0.15 or ls >= min(end_s, hard_end) - 0.25:
            continue
        a = max(ls, start_s + 0.12)
        b = min(le, end_s, hard_end)
        if b - a < 0.45:
            continue
        rows.append({"start_s": round(a, 2), "end_s": round(b, 2), "text": r["text"], "line": r["line"]})
    # 防重叠、留 0.08s 间隙
    for i in range(len(rows)):
        if i + 1 < len(rows):
            nxt = rows[i + 1]["start_s"]
            if rows[i]["end_s"] > nxt - 0.06:
                rows[i]["end_s"] = round(max(rows[i]["start_s"] + 0.35, nxt - 0.06), 2)
    # 尾部留 0.15s 到片尾卡
    for r in rows:
        r["end_s"] = round(min(r["end_s"], hard_end - 0.10), 2)
        if r["end_s"] - r["start_s"] < 0.35:
            r["start_s"] = round(max(r["start_s"], r["end_s"] - 0.35), 2)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--models", default="")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.all:
        plan = sc.load_json(sc.STUDIO / "batches" / "batch-01" / "plan.json")
        tids = plan["theme_ids"] if isinstance(plan, dict) and "theme_ids" in plan else plan["themes"]
    elif args.theme:
        tids = [args.theme]
    else:
        ap.error("需要 --theme 或 --all")
    for tid in tids:
        tdir = find_theme_dir(tid)
        theme = sc.load_json(tdir / "theme.json")
        if not theme.get("vocal"):
            print(f"[lyric-check] {tid} instrumental, skip")
            continue
        models = [sc.resolve_model_slug(m.strip()) for m in args.models.split(",") if m.strip()] or None
        check_theme(tid, force=args.force, models=models)


if __name__ == "__main__":
    main()