# -*- coding: utf-8 -*-
"""
review_theme.py — S4 自动化评审：客观 QA + 五维代理指标 + 同题对比 + 最佳选择。

说明：本批次没有人工试听环节，五维评分为“可复现的声学代理指标”打分（贴合/编曲/人声或旋律/动态情绪/瑕疵控制），
用于筛出异常、给出排序参考与最佳建议；正式定稿前建议人工复听最佳曲目。
产物（写入 themes/<slug>/<tid>/review/）：
  compare.json, compare.md, best-pick.json
用法：
  python review_theme.py --theme 1-01 [--force]
  python review_theme.py --all
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np

from studio_common import STUDIO, load_json, save_json, decode_pcm, now_iso, resolve_model_slug, model_display_name
from qa_audio import evaluate_track
import lyric_check


# ----------------------------------------------------------------------------- 声学特征
def _frames(x, sr, win_s=0.046, hop_s=0.023):
    win = int(win_s * sr)
    hop = int(hop_s * sr)
    n = 1 + max(0, (len(x) - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    return x[idx] * np.hanning(win)[None, :]


def analyze_features(wav_path, vocal, loop, target_bpm):
    a = decode_pcm(wav_path, sr=48000, channels=2).astype(np.float64)
    mono = a.mean(axis=1)
    sr = 48000
    dur = len(mono) / sr
    feat = {"duration_s": round(dur, 2)}
    if dur < 2:
        return feat
    # ---- 频段能量（长时平均功率谱）
    nfft = 4096
    seg = mono[: (len(mono) // nfft) * nfft].reshape(-1, nfft)
    win = np.hanning(nfft)
    psd = np.zeros(nfft // 2 + 1)
    for s in seg[:: max(1, len(seg) // 400)]:
        psd += np.abs(np.fft.rfft(s * win)) ** 2
    psd /= max(1, len(seg[:: max(1, len(seg) // 400)]))
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    tot = psd.sum() + 1e-20

    def band(lo, hi):
        m = (freqs >= lo) & (freqs < hi)
        return float(psd[m].sum() / tot)
    bands = {"sub": band(20, 60), "bass": band(60, 250), "lowmid": band(250, 500),
             "mid": band(500, 2000), "highmid": band(2000, 6000), "air": band(6000, 16000)}
    feat["bands_pct"] = {k: round(v * 100, 2) for k, v in bands.items()}
    cent = float((freqs * psd).sum() / tot)
    feat["spectral_centroid_hz"] = round(cent, 1)
    sp = psd + 1e-20
    feat["spectral_flatness"] = round(float(np.exp(np.mean(np.log(sp))) / np.mean(sp)), 4)
    # 立体声宽度
    mid = (a[:, 0] + a[:, 1]) / 2
    side = (a[:, 0] - a[:, 1]) / 2
    feat["stereo_width"] = round(float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9)), 3)
    # ---- 短时 RMS 曲线（1 秒窗）
    w = sr
    m = len(mono) // w
    rms = np.sqrt(np.mean(mono[: m * w].reshape(m, w) ** 2, axis=1))
    rdb = 20 * np.log10(np.maximum(rms, 1e-9))
    segs = np.array_split(rdb, 10)
    seg_mean = [float(np.mean(s)) for s in segs]
    feat["rms_profile_db"] = [round(v, 1) for v in seg_mean]
    feat["dynamic_range_db"] = round(float(np.percentile(rdb, 95) - np.percentile(rdb, 10)), 2)
    feat["build_db"] = round(float(np.mean(seg_mean[5:8]) - np.mean(seg_mean[:2])), 2)
    feat["tail_drop_db"] = round(float(seg_mean[-1] - np.mean(seg_mean[5:8])), 2)
    # ---- 频谱通量 / 起音密度 / BPM 估计（22.05k 单声道，hop 10ms）
    sr2 = 22050
    x = mono[::2].astype(np.float32)
    winf = _frames(x, sr2, 0.046, 0.010)
    spec = np.abs(np.fft.rfft(winf, axis=1))
    mel_bins = np.linspace(0, spec.shape[1] - 1, 40).astype(int)
    spec = spec[:, mel_bins]
    flux = np.maximum(0, np.diff(np.log1p(spec * 20), axis=0)).sum(axis=1)
    flux = flux - flux.mean()
    # onset 数：局部峰（阈值为 1.5 倍标准差，间隔 >= 60ms）
    thr = 1.5 * flux.std()
    on = 0
    last = -100
    for i in range(1, len(flux) - 1):
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1] and i - last >= 6:
            on += 1
            last = i
    feat["onsets_per_s"] = round(on / dur, 2)
    # BPM：自相关，60–180
    f = flux - flux.mean()
    ac = np.correlate(f, f, mode="full")[len(f) - 1:]
    ac = ac / (ac[0] + 1e-9)
    lo, hi = int(60 / 180 * 100), int(60 / 60 * 100)  # lag in 10ms frames
    lag = lo + int(np.argmax(ac[lo:hi]))
    bpm_est = 60.0 / (lag / 100.0)
    # 细化：取 70–175 范围内最接近的候选（解决倍频）
    cands = [bpm_est, bpm_est * 2, bpm_est / 2]
    cands = [c for c in cands if 60 <= c <= 180]
    bpm_best = min(cands, key=lambda c: abs(c - target_bpm) + (0 if 60 <= c <= 180 else 99))
    feat["bpm_estimate"] = round(float(bpm_best), 1)
    feat["bpm_error"] = round(float(abs(bpm_best - target_bpm)), 1)
    # ---- 人声频段占比 & 调制（300–3400Hz）
    vb = (freqs >= 300) & (freqs < 3400)
    feat["vocal_band_pct"] = round(float(psd[vb].sum() / tot * 100), 1)
    # 中频段短时能量调制（2–6Hz 人声/音节起伏的代理）
    spec2 = np.abs(np.fft.rfft(winf, axis=1))
    fr2 = np.fft.rfftfreq(winf.shape[1], 1 / sr2)
    vm = (fr2 >= 300) & (fr2 < 3400)
    vb_env = np.log1p(spec2[:, vm].mean(axis=1) * 50)
    vb_env = vb_env - vb_env.mean()
    vad = np.correlate(vb_env, vb_env, mode="full")[len(vb_env) - 1:]
    vad = vad / (vad[0] + 1e-9)
    lb = int(1 / 6 * 100)
    hb = int(1 / 1.5 * 100)
    feat["vocal_modulation_peak"] = round(float(vad[lb:hb].max()), 3)
    # ---- 循环衔接相似度（首尾 2 秒 RMS 包络相关）
    if loop and dur > 8:
        head = mono[: 2 * sr]
        tail = mono[-2 * sr:]
        hm = np.sqrt(np.mean(head.reshape(100, -1) ** 2, axis=1))
        tm = np.sqrt(np.mean(tail.reshape(100, -1) ** 2, axis=1))
        cc = float(np.corrcoef(hm, tm)[0, 1]) if hm.std() > 0 and tm.std() > 0 else 0.0
        feat["loop_head_tail_corr"] = round(cc, 3)
        feat["loop_level_diff_db"] = round(float(20 * np.log10((hm.mean() + 1e-9) / (tm.mean() + 1e-9))), 2)
    return feat


# ----------------------------------------------------------------------------- 五维打分
def score_track(feat, qa, theme):
    vocal = bool(theme["vocal"])
    loop = bool(theme["loop"])
    target_bpm = float(theme["bpm"])
    dur_req = float(theme["duration_requested_s"])
    d = {}
    notes = []

    # 1) 风格/场景贴合度（时长/BPM/循环性 是否符合主题规格）
    s = 6.5
    if qa["status"] == "pass":
        s += 1.0
    else:
        notes.append("客观QA未通过")
    d_act = feat.get("duration_s", 0)
    if dur_req > 0 and abs(d_act - dur_req) / dur_req <= 0.15:
        s += 0.8
    elif dur_req > 0 and abs(d_act - dur_req) / dur_req <= 0.5:
        s += 0.3
    else:
        notes.append("时长偏离目标")
    berr = feat.get("bpm_error")
    if berr is not None:
        # 节奏估计对人声/短曲不可靠，仅作加分参考，不因估计偏差扣分或下结论
        if berr <= 6:
            s += 0.6
    if feat.get("bpm_estimate") is None:
        notes.append("未能估计节拍")
    if loop:
        cc = feat.get("loop_head_tail_corr", 0)
        if cc >= 0.5:
            s += 0.5
        elif cc >= 0.2:
            s += 0.2
        else:
            notes.append("首尾包络相似度低，循环衔接需试听")
    d["fit"] = round(max(3.0, min(10.0, s)), 1)

    # 2) 编曲层次（频段平衡、立体声宽度、频谱丰富度）
    s = 6.0
    b = feat.get("bands_pct", {})
    if b.get("bass", 0) >= 5:
        s += 0.6
    if b.get("highmid", 0) + b.get("air", 0) >= 3:
        s += 0.6
    if b.get("lowmid", 0) + b.get("mid", 0) >= 15:
        s += 0.5
    if 0.06 <= feat.get("stereo_width", 0) <= 0.9:
        s += 0.8
    if 0.12 <= feat.get("spectral_flatness", 1) <= 0.55:
        s += 0.5
    if feat.get("onsets_per_s", 0) >= 1.0:
        s += 0.7
    d["arrangement"] = round(max(3.0, min(10.0, s)), 1)

    # 3) 人声 / 旋律质量（代理）
    s = 6.0
    vb = feat.get("vocal_band_pct", 0)
    vm = feat.get("vocal_modulation_peak", 0)
    if vocal:
        if 18 <= vb <= 70:
            s += 1.2
        elif 8 <= vb <= 82:
            s += 0.4
        else:
            notes.append("人声频段占比异常，需试听确认人声是否清晰")
        if vm >= 0.35:
            s += 1.2
        elif vm >= 0.2:
            s += 0.5
        if feat.get("spectral_flatness", 1) < 0.35:
            s += 0.5
    else:
        if 0.15 <= feat.get("spectral_flatness", 1) <= 0.55:
            s += 1.2
        if 0.5 <= feat.get("onsets_per_s", 0) <= 5:
            s += 0.8
        if 400 <= feat.get("spectral_centroid_hz", 0) <= 3500:
            s += 0.8
        if feat.get("vocal_modulation_peak", 0) >= 0.2:
            s += 0.3
    d["vocal_or_melody"] = round(max(3.0, min(10.0, s)), 1)

    # 4) 动态与情绪推进
    s = 6.0
    dr = feat.get("dynamic_range_db", 0)
    if 4 <= dr <= 18:
        s += 1.2
    elif dr > 1.5:
        s += 0.4
    else:
        notes.append("动态近乎平直")
    bd = feat.get("build_db", 0)
    if bd >= 1.0:
        s += 1.3
    elif bd >= 0:
        s += 0.5
    else:
        notes.append("后半段未形成推进")
    if not loop:
        td = feat.get("tail_drop_db", 0)
        if td <= -1.0:
            s += 0.6
        elif td > 1.5:
            notes.append("结尾突然抬升")
    else:
        s += 0.5  # 循环型曲目不要求尾段衰减
    prof = feat.get("rms_profile_db", [])
    if len(prof) == 10:
        # 结构起伏：段间标准差
        sd = float(np.std(prof))
        if 1.0 <= sd <= 8:
            s += 0.6
        elif sd < 0.5:
            notes.append("全曲段落起伏小")
    d["dynamics"] = round(max(3.0, min(10.0, s)), 1)

    # 5) 瑕疵控制
    s = 9.5
    m = qa.get("metrics", {}).get("master", {})
    if qa["status"] != "pass":
        s -= 3.0
    if m.get("clipped_samples", 0) > 0:
        s -= 3.0
    if m.get("silent_ratio", 0) > 0.15:
        s -= 1.5
    if m.get("lead_silence_s", 0) > 3.0:
        s -= 1.0
    if (not loop) and m.get("tail_silence_s", 0) > 4.0:
        s -= 0.8
    if abs(m.get("dc_offset", [0])[0]) > 0.01:
        s -= 1.0
    if b.get("air", 0) > 25:
        s -= 0.6
        notes.append("高频偏亮，注意刺耳")
    if qa["status"] == "pass" and s >= 9.0:
        s = 9.5
    d["flaw_control"] = round(max(2.0, min(10.0, s)), 1)

    total = round(sum(d.values()), 2)
    return d, total, notes


def review_theme(tid, force=False):
    from studio_common import load_json as lj
    tax = lj(STUDIO / "taxonomy" / "themes.json")
    entry = next(t for t in tax["themes"] if t["id"] == tid)
    slug = entry["category_slug"]
    tdir = STUDIO / "themes" / slug / tid
    theme = lj(tdir / "theme.json")
    rev_dir = tdir / "review"
    rev_dir.mkdir(parents=True, exist_ok=True)
    if (rev_dir / "compare.json").exists() and not force:
        return lj(rev_dir / "compare.json")

    models = {}
    for raw_mid in theme["models"]:
        mid = resolve_model_slug(raw_mid)
        mdir = tdir / "models" / mid
        rec = lj(mdir / "recipe.json")
        if not rec:
            models[mid] = {"model_id": mid, "model_slug": mid, "status": "missing"}
            continue
        qa = rec.get("qa") or evaluate_track(str(mdir / "raw.flac"), str(mdir / "master.wav"),
                                             str(mdir / "music_320k.mp3"), float(theme["duration_requested_s"]))
        feat = analyze_features(str(mdir / "master.wav"), theme["vocal"], theme["loop"], float(theme["bpm"]))
        dims, total, notes = score_track(feat, qa, theme)
        models[mid] = {
            "model_id": mid,
            "model_slug": mid,
            "model_name": rec.get("model_name") or model_display_name(mid),
            "release_status": rec.get("release_status"),
            "qa_status": qa["status"],
            "qa_failed_checks": qa.get("failed_checks", []),
            "metrics": {
                "lufs": qa.get("metrics", {}).get("master", {}).get("lufs"),
                "true_peak": qa.get("metrics", {}).get("master", {}).get("true_peak"),
                "lra": qa.get("metrics", {}).get("master", {}).get("lra"),
                "duration_actual": feat.get("duration_s"),
            },
            "features": feat,
            "dimensions": dims,
            "total": total,
            "rejected": qa["status"] != "pass",
            "review_notes": notes,
            "elapsed_s": rec.get("elapsed_s"),
        }

    # ---- 人声主题：本地 ASR 歌词完整度门禁（漏唱/截断的模型不能排在完整演唱的模型前面）
    lyric_enabled = bool(theme.get("vocal"))
    lyric_meta = {"enabled": lyric_enabled, "gate_threshold": lyric_check.GATE_THRESHOLD,
                  "asr_model": lyric_check.ASR_MODEL_NAME}
    if lyric_enabled:
        try:
            lc = lyric_check.check_theme(tid, force=force)
            for mid, m in models.items():
                lm = (lc.get("models") or {}).get(mid)
                if lm and lm.get("status") == "checked":
                    m["lyric"] = {
                        "coverage": lm.get("coverage"),
                        "lines_matched": lm.get("lines_matched"),
                        "lines_total": lm.get("lines_total"),
                        "gate_pass": lm.get("gate_pass"),
                        "gate_threshold": lm.get("gate_threshold", lyric_check.GATE_THRESHOLD),
                        "missing_lines": lm.get("missing_lines", []),
                        "token_coverage": lm.get("token_coverage"),
                    }
                    if not lm.get("gate_pass"):
                        m.setdefault("review_notes", []).append(
                            f"歌词完整度门禁未通过：{lm.get('lines_matched')}/{lm.get('lines_total')} 行被唱到，"
                            f"缺失行 {lm.get('missing_lines')}（阈值 {lyric_check.GATE_THRESHOLD:.0%}）"
                        )
                else:
                    m["lyric"] = {"coverage": 0.0, "lines_matched": 0, "lines_total": lm.get("lines_total") if lm else 0,
                                  "gate_pass": False, "gate_threshold": lyric_check.GATE_THRESHOLD,
                                  "missing_lines": []}
        except Exception as e:  # ASR 缺失不应让评审脚本直接崩溃，但必须显式标记未通过
            lyric_meta["error"] = str(e)[:500]
            print(f"[review] {tid} lyric_check failed: {e}", flush=True)
            for m in models.values():
                m["lyric"] = {"coverage": 0.0, "lines_matched": 0, "lines_total": None,
                              "gate_pass": False, "gate_threshold": lyric_check.GATE_THRESHOLD,
                              "missing_lines": [], "error": str(e)[:200]}
    else:
        for m in models.values():
            m["lyric"] = None

    def _lyric_pass(m):
        if not lyric_enabled:
            return True
        return bool((m.get("lyric") or {}).get("gate_pass"))

    # 同分次序：人声主题先过歌词完整度门禁 → 总分 → 立体声宽度；仍相同则按主题模型顺序（稳定排序）
    ranked = sorted([m for m in models.values() if m.get("total") is not None and not m["rejected"]],
                    key=lambda m: (1 if _lyric_pass(m) else 0, m["total"], m.get("features", {}).get("stereo_width", 0)),
                    reverse=True)
    rejected = [m["model_id"] for m in models.values() if m.get("rejected")]
    public_ranked = [m for m in ranked if m.get("release_status") == "open" and _lyric_pass(m)]
    public_winner = public_ranked[0] if public_ranked else None
    if lyric_enabled:
        # 人声主题：自动首选只从未 rejected 且过歌词完整度门禁的曲目中选；若有公开可用的 open 曲目，优先公开首选
        eligible = [m for m in ranked if _lyric_pass(m)]
        winner = public_winner or (eligible[0] if eligible else None)
    else:
        winner = ranked[0] if ranked else None

    dim_names = {"fit": "风格/场景贴合度", "arrangement": "编曲层次", "vocal_or_melody": "人声/旋律质量",
                 "dynamics": "动态与情绪推进", "flaw_control": "瑕疵控制"}

    def _reason(m):
        if not m:
            return "本主题没有同时通过客观 QA、歌词完整度门禁（人声主题）且可公开下载的曲目。"
        lyr = m.get("lyric") or {}
        lyr_txt = ""
        if lyric_enabled:
            lyr_txt = (f"；本地 ASR 歌词检查 {lyr.get('lines_matched')}/{lyr.get('lines_total')} 行"
                       f"（覆盖率 {float(lyr.get('coverage') or 0):.0%}，门禁 {'通过' if lyr.get('gate_pass') else '未通过'}，"
                       f"缺失行 {lyr.get('missing_lines')}）")
        return (
            f"自动评审首选 {m['model_id']}（{m.get('model_name','')}）：五维合计 {m['total']}/50，"
            + "、".join(f"{dim_names[k]} {m['dimensions'][k]}" for k in dim_names)
            + lyr_txt
            + "。说明：本批次无人工试听，五维评分为基于声学代理指标（BPM/时长/循环衔接、频段平衡与立体声宽度、"
              "人声频段占比与调制、动态推进、客观瑕疵）的自动评审；人声主题优先要求歌词完整度（缺失行越少越优先），"
              "建议定稿前人工复听确认。"
        )

    reason = _reason(winner)
    public_reason = _reason(public_winner) if public_winner else (
        "本主题没有同时满足 release_status=open、客观 QA 通过、歌词完整度门禁（全部歌词行被唱到）的曲目。"
        if lyric_enabled else "本主题没有 release_status=open 且通过客观 QA 的曲目。"
    )
    method = ("automated five-dimension proxy review (no human listening) + local ASR lyric completeness gate"
              if lyric_enabled else "automated five-dimension proxy review (no human listening); objective QA gating")

    result = {
        "theme_id": tid,
        "theme_title": theme["title"],
        "category": theme["category_slug"],
        "vocal": theme["vocal"],
        "reviewed_at": now_iso(),
        "method": method,
        "lyric_check": lyric_meta,
        "dimension_names": dim_names,
        "models": models,
        "ranking": [m["model_id"] for m in ranked],
        "rejected_models": rejected,
        "best": {
            "model_id": winner["model_id"] if winner else None,
            "model_slug": winner["model_id"] if winner else None,
            "model_name": winner.get("model_name") if winner else None,
            "total": winner["total"] if winner else None,
            "dimensions": winner["dimensions"] if winner else None,
            "release_status": winner.get("release_status") if winner else None,
            "lyric": winner.get("lyric") if winner else None,
            "reason": reason,
        } if winner else None,
        "public_best": {
            "model_id": public_winner["model_id"],
            "model_slug": public_winner["model_id"],
            "model_name": public_winner.get("model_name"),
            "total": public_winner["total"],
            "dimensions": public_winner["dimensions"],
            "release_status": public_winner.get("release_status", "open"),
            "lyric": public_winner.get("lyric"),
            "reason": public_reason,
        } if public_winner else None,
        "scores": {k: {"total": v.get("total"), "dimensions": v.get("dimensions"),
                       "release_status": v.get("release_status"), "rejected": v.get("rejected"),
                       "lyric": v.get("lyric")}
                   for k, v in models.items()},
    }
    save_json(rev_dir / "compare.json", result)

    # ---- compare.md
    lines = [f"# 对比卡 · {tid} {theme['title']}", "",
             f"- 大类：{theme['category_slug']}　形态：{'人声（3 模型）' if theme['vocal'] else '器乐（4 模型）'}　"
             f"BPM {theme['bpm']}　调性 {theme['keyscale']}　目标时长 {theme['duration_requested_s']}s　循环：{'是' if theme['loop'] else '否'}",
             "- 方法：客观 QA 门禁（48k/立体声/-16 LUFS/真峰值≤-1 dBTP/无削波/无异常静音/完整解码）+ 五维声学代理指标自动评审"
             + (" + 本地 ASR 歌词完整度门禁（faster-whisper-small，要求全部歌词行被唱到，漏行即不通过）" if lyric_enabled else "")
             + "；**无人工试听**，建议定稿前复听首选。", "",
             "| 模型 | QA | 总分/50 | 歌词覆盖(行) | 风格场景贴合 | 编曲层次 | 人声/旋律 | 动态情绪 | 瑕疵控制 | LUFS | 真峰值 | 时长(s) | 估计BPM | 发布状态 |",
             "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for mid in theme["models"]:
        m = models.get(mid)
        if not m or m.get("total") is None:
            lines.append(f"| {mid} | MISSING | - | - | - | - | - | - | - | - | - | - | - | - |")
            continue
        dims = m["dimensions"]
        mt = m["metrics"]
        lyr = m.get("lyric")
        if lyr:
            lyr_cell = f"{lyr.get('lines_matched')}/{lyr.get('lines_total')} ({float(lyr.get('coverage') or 0):.0%}) {'✓' if lyr.get('gate_pass') else '✗'}"
        else:
            lyr_cell = "-"
        lines.append(
            f"| {m.get('model_name') or mid}（{mid}） | {m['qa_status'].upper()} | {m['total']} | {lyr_cell} | {dims['fit']} | {dims['arrangement']} | {dims['vocal_or_melody']} | "
            f"{dims['dynamics']} | {dims['flaw_control']} | {mt['lufs']} | {mt['true_peak']} | {mt['duration_actual']} | "
            f"{m['features'].get('bpm_estimate')} | {m['release_status']} |")
    lines += ["", "## 自动评审结论", ""]
    if winner:
        lines.append(f"**自动首选（参考）：{winner.get('model_name') or winner['model_id']}（{winner['model_id']}）**，总分 {winner['total']}/50；发布状态 {winner.get('release_status')}。")
        if public_winner:
            lines.append(f"**公开首选：{public_winner.get('model_name') or public_winner['model_id']}（{public_winner['model_id']}）**，总分 {public_winner['total']}/50。")
        lines.append("")
        lines.append(reason)
    else:
        lines.append(reason)
    if rejected:
        lines += ["", f"**rejected（客观 QA 未通过，不进公开素材库）**：{', '.join(rejected)}"]
    for mid in theme["models"]:
        m = models.get(mid)
        if m and m.get("review_notes"):
            lines.append(f"- {mid} 备注：{'；'.join(m['review_notes'])}")
    lines += ["", "## 逐曲特征摘录", "",
              "| 模型 | 频段占比 低/中/高(%) | 立体声宽度 | 动态范围(dB) | 推进(dB) | 起音/s | 循环首尾相关 | 频谱平坦度 |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for mid in theme["models"]:
        m = models.get(mid)
        if not m or not m.get("features"):
            continue
        f = m["features"]
        b = f.get("bands_pct", {})
        lines.append(
            f"| {mid} | {b.get('sub',0)+b.get('bass',0):.1f}/{b.get('lowmid',0)+b.get('mid',0):.1f}/{b.get('highmid',0)+b.get('air',0):.1f} | "
            f"{f.get('stereo_width')} | {f.get('dynamic_range_db')} | {f.get('build_db')} | {f.get('onsets_per_s')} | "
            f"{f.get('loop_head_tail_corr','-')} | {f.get('spectral_flatness')} |")
    lines += ["", "_数据：compare.json；音频文件：`models/<model-slug>/master.wav` / `music_320k.mp3`。_"]
    (rev_dir / "compare.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _pick_obj(m):
        if not m:
            return None
        return {
            "model_slug": m["model_id"], "model_name": m.get("model_name"),
            "total": m["total"], "dimensions": m["dimensions"], "release_status": m.get("release_status"),
            "lyric": m.get("lyric"),
            "audio": {"master_wav": f"models/{m['model_id']}/master.wav", "mp3": f"models/{m['model_id']}/music_320k.mp3",
                      "raw_flac": f"models/{m['model_id']}/raw.flac"},
        }

    scores = {k: {"total": v.get("total"), "dimensions": v.get("dimensions"),
                  "release_status": v.get("release_status"), "rejected": v.get("rejected"),
                  "lyric": v.get("lyric")}
              for k, v in models.items()}
    if winner:
        save_json(rev_dir / "best-pick.json", {
            "theme_id": tid, "title": theme["title"], "best_model": winner["model_id"],
            "model_slug": winner["model_id"], "model_name": winner.get("model_name"),
            "total": winner["total"], "dimensions": winner["dimensions"],
            "release_status": winner.get("release_status"),
            "lyric": winner.get("lyric"),
            "audio": {"master_wav": f"models/{winner['model_id']}/master.wav", "mp3": f"models/{winner['model_id']}/music_320k.mp3",
                      "raw_flac": f"models/{winner['model_id']}/raw.flac"},
            "reason": reason, "rejected_models": rejected, "decided_at": now_iso(),
            "selection_basis": "automated_proxy_review+local_lyric_check" if lyric_enabled else "automated_proxy_review",
            "best_pick": _pick_obj(winner),
            "public_best_pick": _pick_obj(public_winner),
            "public_best_model": public_winner["model_id"] if public_winner else None,
            "scores": scores,
            "lyric_check": lyric_meta,
            "method": method,
            "notes": ["自动首选仅供参考，建议人工复听确认；人声主题先过本地 ASR 歌词完整度门禁（全部歌词行被唱到，漏行即不通过），"
                      "再按五维总分排序；公开首选只在 release_status=open 且过歌词门禁的合格曲目中排序。"],
        })
    else:
        save_json(rev_dir / "best-pick.json", {"theme_id": tid, "title": theme["title"], "best_model": None,
                                               "best_pick": None, "public_best_pick": None, "public_best_model": None,
                                               "scores": scores, "rejected_models": rejected})
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    tids = []
    if args.all:
        plan = load_json(STUDIO / "batches" / "batch-01" / "plan.json")
        tids = plan["theme_ids"] if isinstance(plan, dict) and "theme_ids" in plan else plan["themes"]
    elif args.theme:
        tids = [args.theme]
    for tid in tids:
        r = review_theme(tid, args.force)
        b = r.get("best") or {}
        print(f"[review] {tid} best={b.get('model_id')} total={b.get('total')} rejected={r.get('rejected_models')}", flush=True)


if __name__ == "__main__":
    main()
