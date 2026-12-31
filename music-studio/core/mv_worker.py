# -*- coding: utf-8 -*-
"""
mv_worker.py — S5 最佳配 MV 生产流水线（本地模型：Z-Image Turbo 关键帧 + LTX-2.5 图生视频 + ffmpeg 合成）。

用法：
  python mv_worker.py setup    --theme 1-01
  python mv_worker.py keyframes --theme 1-01 [--shots s01,s02] [--force]
  python mv_worker.py shots    --theme 1-01 [--shots s01,s02] [--force]
  python mv_worker.py assemble --theme 1-01
  python mv_worker.py all      --theme 1-01 [--force]
  python mv_worker.py all      --all

单镜规格：1280×704 @24fps，4.0s/镜（target 96 帧，LTX gen_len=97 帧，8n+1）；关键帧 Z-Image Turbo（8 步）。
成片：1280×704 H.264 + AAC 320k，音乐取 best-pick 的 master.wav 前 N 秒（N=镜数×4，结尾 1.8s 淡出），ASS 字幕（Noto Serif/Sans SC）。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from studio_common import (STUDIO, COMFY_ROOT, COMFY_OUT, FFMPEG, PYTHON, load_json, save_json, now_iso,
                           comfy_free, comfy_submit, comfy_wait, ffmpeg_run, measure_loudness,
                           check_decode_integrity, container_info, TARGET_LUFS)
from mv_storyboards import STYLES, STORIES
import lyric_check

FPS = 24
W, H = 1280, 704
SHOT_S = 4.0
SHOT_FRAMES = int(SHOT_S * FPS)  # 96
GEN_LEN = 97  # 8n+1 >= 96
COMFY_IN = COMFY_ROOT / "input"
FONTS_DIR = STUDIO / "core" / "fonts"
FONT_SERIF = str(FONTS_DIR / "NotoSerifSC-VF.ttf")
FONT_SANS = str(FONTS_DIR / "NotoSansSC-VF.ttf")


def ff_esc(p):
    """ffmpeg filtergraph 路径转义（Windows 盘符冒号）。"""
    return str(p).replace("\\", "/").replace(":", "\\:")

SIG1 = "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"
SIG2 = "0.85, 0.7250, 0.4219, 0.0"

KF_MODEL_NAME = "Z-Image Turbo (z_image_turbo_nvfp4, 8 steps)"
VIDEO_MODEL_NAME = "LTX-2.5 22B distilled NVFP4 (two-stage i2v, 1280x704)"


# ----------------------------------------------------------------------------- helpers
def plan_tids():
    plan = load_json(STUDIO / "batches" / "batch-01" / "plan.json")
    return list(plan["themes"])


def theme_paths(tid):
    themes = load_json(STUDIO / "taxonomy" / "themes.json")["themes"]
    ent = next(t for t in themes if t["id"] == tid)
    tdir = STUDIO / "themes" / ent["category_slug"] / tid
    theme = load_json(tdir / "theme.json")
    return tdir, theme


def media_duration(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
    if not m:
        return None
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def tidc(tid):
    return tid.replace("-", "")


# ----------------------------------------------------------------------------- setup
def cmd_setup(tid, force=False):
    tdir, theme = theme_paths(tid)
    mv = tdir / "mv"
    for d in ("keyframes", "shots", "final", "qa", "records", "records/workflows", "tmp"):
        (mv / d).mkdir(parents=True, exist_ok=True)
    bp = load_json(tdir / "review" / "best-pick.json")
    if not bp or not bp.get("best_model"):
        raise RuntimeError(f"{tid}: 没有 best-pick，不能做 MV")
    if theme.get("vocal") and (bp.get("lyric_check") or {}).get("enabled"):
        lyr = (bp.get("best_pick") or {}).get("lyric") or {}
        if not lyr.get("gate_pass"):
            raise RuntimeError(f"{tid}: best-pick 未通过歌词完整度门禁，拒绝生成/重建字幕不匹配的 MV")
    if (mv / "storyboard.json").exists() and not force:
        return load_json(mv / "storyboard.json")

    idx = plan_tids().index(tid)
    style = STYLES[tid]
    story = STORIES[tid]
    model_id = bp["best_model"]
    audio_wav = tdir / "models" / model_id / "master.wav"
    audio_dur = media_duration(audio_wav) or 0
    n = len(story)
    full_s = n * SHOT_S
    total_s = min(full_s, math.floor(audio_dur * FPS) / FPS) if audio_dur else full_s
    shots = []
    for i, s in enumerate(story):
        start = round(i * SHOT_S, 3)
        end = min(round((i + 1) * SHOT_S, 3), round(total_s, 3))
        if end <= start:
            break
        target_frames = int(round((end - start) * FPS))
        kf_seed = 202620000 + idx * 100 + i
        ltx_seed = 202630000 + idx * 100 + i * 7
        kf_prompt = s["scene"] + " " + style["keyframe_style"]
        motion_prompt = (style["motion_style"] + " " + s["motion"] +
                         " Audio: soft natural ambience only, no music, no dialogue, no singing.")
        shots.append({
            "index": i + 1, "id": f"s{i + 1:02d}",
            "start_s": start, "end_s": end, "duration_s": round(end - start, 3),
            "target_frames": target_frames, "gen_len": GEN_LEN,
            "kf_seed": kf_seed, "ltx_seed": ltx_seed,
            "scene": s["scene"], "motion": s["motion"], "caption": s["caption"],
            "kf_prompt": kf_prompt, "motion_prompt": motion_prompt,
        })
    rec = load_json(tdir / "models" / model_id / "recipe.json") or {}
    sb = {
        "theme_id": tid, "title": theme["title"], "title_zh": style["title_zh"], "title_en": style["title_en"],
        "category_slug": theme["category_slug"], "vocal": theme["vocal"], "loop": theme["loop"],
        "bpm": theme["bpm"], "keyscale": theme["keyscale"],
        "mv_spec": {"width": W, "height": H, "fps": FPS, "shot_s": SHOT_S, "total_s": round(total_s, 3),
                    "shot_count": len(shots), "format": "MP4 H.264 yuv420p + AAC 320k"},
        "audio": {"model_id": model_id, "model_name": rec.get("model_name"), "weight_file": rec.get("weight_file"),
                  "release_status": bp.get("release_status"),
                  "source_wav": f"models/{model_id}/master.wav", "source_mp3": f"models/{model_id}/music_320k.mp3",
                  "excerpt_start_s": 0.0, "excerpt_end_s": round(total_s, 3), "source_duration_s": audio_dur},
        "video_model": {"keyframe": KF_MODEL_NAME, "video": VIDEO_MODEL_NAME},
        "palette": theme["mv_direction"]["palette"], "style": theme["mv_direction"]["style"],
        "concept": theme["mv_direction"]["concept"], "characters": theme["mv_direction"].get("characters", ""),
        "negative": style["negative"], "motion_negative": style["motion_negative"],
        "shots": shots,
        "notes": ("人声主题歌词字幕由本地 ASR 对齐实际演唱生成，只显示实际唱到的行（见 lyric_cues / lyric_alignment）；"
                  if theme.get("vocal") else "器乐氛围字幕为分镜字幕（每镜一句，示意排布）。")
                 + "视频模型自带音频不采用，成片音轨仅使用最佳曲目音乐。",
        "created_at": now_iso(),
    }
    save_json(mv / "storyboard.json", sb)

    # storyboard.md
    lines = [f"# 分镜表 · {tid} {theme['title']}（{style['title_zh']} / {style['title_en']}）", "",
             f"- 成片规格：{W}×{H} @ {FPS}fps，{len(shots)} 镜 × {SHOT_S:.0f}s ≈ {total_s:.1f}s；{sb['mv_spec']['format']}",
             f"- 音乐（best-pick）：{model_id} {rec.get('model_name','')}（{bp.get('release_status')}）；取 `{sb['audio']['source_wav']}` 前 {total_s:.1f}s",
             f"- 关键帧模型：{KF_MODEL_NAME}；视频模型：{VIDEO_MODEL_NAME}",
             f"- 画面方向：{theme['mv_direction']['concept']}",
             f"- 色彩：{theme['mv_direction']['palette']}；风格：{theme['mv_direction']['style']}", "",
             "| 镜号 | 时间(s) | 帧数 | 字幕 | 画面（关键帧提示词摘要） | 运动 |", "|---|---|---:|---|---|---|"]
    for s in shots:
        sc = s["scene"].split(".")[0][:90]
        mo = s["motion"].split(".")[0][:90]
        lines.append(f"| {s['id']} | {s['start_s']:.1f}–{s['end_s']:.1f} | {s['target_frames']} | {s['caption']} | {sc} | {mo} |")
    (mv / "storyboard.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[setup] {tid} shots={len(shots)} total={total_s:.2f}s audio_dur={audio_dur} best={model_id}", flush=True)
    if theme.get("vocal"):
        sync_vocal_lyrics(tid)
        sb = load_json(mv / "storyboard.json")
    return sb


def sync_vocal_lyrics(tid, force_lc=False):
    """人声 MV 字幕对齐：用本地 ASR 逐句时间轴替换手写分镜字幕，只显示实际唱到的歌词行。"""
    tdir, theme = theme_paths(tid)
    if not theme.get("vocal"):
        print(f"[sync-lyrics] {tid} instrumental, skip", flush=True)
        return None
    mv = tdir / "mv"
    sb = load_json(mv / "storyboard.json")
    if not sb:
        raise RuntimeError(f"{tid}: storyboard.json not found")
    total_s = float(sb["mv_spec"]["total_s"])
    audio = sb["audio"]
    model_id = audio["model_id"]
    lc = lyric_check.check_theme(tid, force=force_lc)
    lm = (lc.get("models") or {}).get(model_id) or {}
    if lm.get("status") != "checked":
        raise RuntimeError(f"{tid}: lyric-check 没有 {model_id} 的结果，无法同步人声 MV 字幕")
    end_card_t0 = max(0.0, total_s - 2.8)
    cues = lyric_check.align_excerpt(
        tid, model_id,
        float(audio.get("excerpt_start_s", 0.0)), float(audio.get("excerpt_end_s", total_s)),
        limit_end_s=max(0.0, end_card_t0 - 0.15), lyric_check=lc,
    )
    # 镜头 caption 同步为覆盖该镜时间最长的实际歌词句；无歌词的纯音乐镜头用 ♪
    for s in sb["shots"]:
        a, b = float(s["start_s"]), float(s["end_s"])
        best, best_ov = None, 0.0
        for c in cues:
            ov = max(0.0, min(b, c["end_s"]) - max(a, c["start_s"]))
            if ov > best_ov:
                best, best_ov = c, ov
        s["caption"] = best["text"] if best else "♪"
    sb["lyric_cues"] = cues
    sb["lyric_alignment"] = {
        "source": "review/lyric-check.json",
        "method": "local faster-whisper word timestamps + pinyin token sequence alignment; no online API",
        "model_id": model_id,
        "lines_total": lm.get("lines_total"),
        "lines_matched": lm.get("lines_matched"),
        "coverage": lm.get("coverage"),
        "gate_pass": lm.get("gate_pass"),
        "missing_lines": lm.get("missing_lines", []),
        "cues_in_excerpt": len(cues),
        "excerpt_start_s": audio.get("excerpt_start_s", 0.0),
        "excerpt_end_s": audio.get("excerpt_end_s", total_s),
        "synced_at": now_iso(),
    }
    sb["notes"] = ("人声主题歌词字幕来自 lyrics/lyrics.txt 中实际唱到且对齐到演唱时间的行（本地 ASR）；"
                   "未唱到的行不会显示；视频模型自带音频不采用，成片音轨仅使用最佳曲目音乐。")
    save_json(mv / "storyboard.json", sb)
    # 重写分镜表（时间轴/字幕随同步结果更新）
    bp = load_json(tdir / "review" / "best-pick.json") or {}
    rec = load_json(tdir / "models" / model_id / "recipe.json") or {}
    style = STYLES[tid]
    lines = [f"# 分镜表 · {tid} {theme['title']}（{style['title_zh']} / {style['title_en']}）", "",
             f"- 成片规格：{W}×{H} @ {FPS}fps，{len(sb['shots'])} 镜 × {SHOT_S:.0f}s ≈ {total_s:.1f}s；{sb['mv_spec']['format']}",
             f"- 音乐（best-pick）：{model_id} {rec.get('model_name','')}（{bp.get('release_status')}）；取 `{sb['audio']['source_wav']}` 前 {total_s:.1f}s",
             f"- 歌词对齐：{lm.get('lines_matched')}/{lm.get('lines_total')} 行被唱到（覆盖率 {float(lm.get('coverage') or 0):.0%}，"
             f"门禁 {'PASS' if lm.get('gate_pass') else 'FAIL'}）；本 MV 片段内显示 {len(cues)} 句实际演唱字幕；缺失行 {lm.get('missing_lines')}",
             f"- 关键帧模型：{KF_MODEL_NAME}；视频模型：{VIDEO_MODEL_NAME}",
             f"- 画面方向：{theme['mv_direction']['concept']}",
             f"- 色彩：{theme['mv_direction']['palette']}；风格：{theme['mv_direction']['style']}", "",
             "| 镜号 | 时间(s) | 帧数 | 实际字幕 | 画面（关键帧提示词摘要） | 运动 |", "|---|---|---:|---|---|---|"]
    for s in sb["shots"]:
        sc = s["scene"].split(".")[0][:90]
        mo = s["motion"].split(".")[0][:90]
        lines.append(f"| {s['id']} | {s['start_s']:.1f}–{s['end_s']:.1f} | {s['target_frames']} | {s['caption']} | {sc} | {mo} |")
    lines += ["", "## 实际演唱字幕时间轴（MV 片段内）", "", "| 起始(s) | 结束(s) | 歌词行 | 字幕 |", "|---:|---:|---:|---|"]
    for c in cues:
        lines.append(f"| {c['start_s']:.2f} | {c['end_s']:.2f} | L{c['line']:02d} | {c['text']} |")
    (mv / "storyboard.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (mv / "subs.ass").write_text(build_ass(sb, total_s), encoding="utf-8")
    print(f"[sync-lyrics] {tid} model={model_id} coverage={lm.get('lines_matched')}/{lm.get('lines_total')} "
          f"gate={'PASS' if lm.get('gate_pass') else 'FAIL'} cues={len(cues)}", flush=True)
    return sb


# ----------------------------------------------------------------------------- keyframes (Z-Image Turbo)
def zimage_wf(prompt, negative, seed, prefix, width=W, height=H):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_nvfp4.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b_fp4_mixed.safetensors", "type": "lumina2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "7": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["7", 0], "seed": seed, "steps": 8, "cfg": 1.0,
                                                  "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1.0,
                                                  "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": prefix}},
    }


def cmd_keyframes(tid, only=None, force=False):
    tdir, theme = theme_paths(tid)
    mv = tdir / "mv"
    sb = load_json(mv / "storyboard.json")
    if not sb:
        sb = cmd_setup(tid)
    logp = mv / "records" / "keyframes.jsonl"
    COMFY_IN.mkdir(parents=True, exist_ok=True)
    first = True
    for s in sb["shots"]:
        if only and s["id"] not in only:
            continue
        dst = mv / "keyframes" / f"{s['id']}.png"
        if dst.exists() and dst.stat().st_size > 50000 and not force:
            print(f"[kf] {tid} {s['id']} SKIP", flush=True)
            continue
        if first:
            comfy_free(1.5)
            first = False
        wf = zimage_wf(s["kf_prompt"], sb["negative"], s["kf_seed"], f"music_studio/mv/{tidc(tid)}/kf_{s['id']}")
        save_json(mv / "records" / "workflows" / f"kf_{s['id']}.json", wf)
        t0 = time.time()
        try:
            pid = comfy_submit(wf, client_id=f"mv-kf-{tid}")
            entry, el = comfy_wait(pid, timeout=600, poll=1.5)
            img = None
            for node in entry.get("outputs", {}).values():
                for im in node.get("images", []) or []:
                    img = im
                    break
            if not img:
                raise RuntimeError("no image output")
            src = COMFY_OUT / img.get("subfolder", "") / img["filename"]
            shutil.copyfile(src, dst)
            rec = {"shot": s["id"], "status": "ok", "seed": s["kf_seed"], "seconds": round(time.time() - t0, 1),
                   "width": W, "height": H, "model": KF_MODEL_NAME, "file": str(dst), "prompt": s["kf_prompt"]}
            print(f"[kf] {tid} {s['id']} OK {rec['seconds']}s", flush=True)
        except Exception as e:
            rec = {"shot": s["id"], "status": "fail", "seed": s["kf_seed"], "seconds": round(time.time() - t0, 1),
                   "error": str(e)[:1500], "prompt": s["kf_prompt"]}
            print(f"[kf] {tid} {s['id']} FAIL {str(e)[:300]}", flush=True)
        with open(logp, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if rec["status"] != "ok":
            return False
    return True


# ----------------------------------------------------------------------------- shots (LTX-2.5 i2v two-stage)
def ltx_i2v_wf(prompt, negative, seed, input_image, prefix):
    half_w, half_h = W // 2, H // 2
    wf = {}
    def add(ct, inputs):
        nid = str(len(wf) + 1)
        wf[nid] = {"class_type": ct, "inputs": inputs}
        return nid
    unet = add("UNETLoader", {"unet_name": "ltx-2.5-22b-distilled-transformer-nvfp4.safetensors", "weight_dtype": "default"})
    clip = add("CLIPLoader", {"clip_name": "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", "type": "ltxv", "device": "default"})
    vae = add("VAELoader", {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"})
    avae = add("VAELoader", {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"})
    ups = add("LatentUpscaleModelLoader", {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"})
    pos = add("CLIPTextEncode", {"text": prompt, "clip": [clip, 0]})
    neg = add("CLIPTextEncode", {"text": negative, "clip": [clip, 0]})
    cond = add("LTXVConditioning", {"positive": [pos, 0], "negative": [neg, 0], "frame_rate": float(FPS)})
    empty = add("EmptyLTXVLatentVideo", {"width": half_w, "height": half_h, "length": GEN_LEN, "batch_size": 1})
    load_img = add("LoadImage", {"image": input_image})
    scaled = add("ImageScale", {"image": [load_img, 0], "upscale_method": "lanczos", "width": W, "height": H, "crop": "center"})
    prep = add("LTXVPreprocess", {"image": [scaled, 0], "img_compression": 18})
    inp1 = add("LTXVImgToVideoInplace", {"vae": [vae, 0], "image": [prep, 0], "latent": [empty, 0], "strength": 0.7, "bypass": False})
    alat = add("LTXVEmptyLatentAudio", {"frames_number": GEN_LEN, "frame_rate": float(FPS), "batch_size": 1, "audio_vae": [avae, 0]})
    av = add("LTXVConcatAVLatent", {"video_latent": [inp1, 0], "audio_latent": [alat, 0]})
    n1 = add("RandomNoise", {"noise_seed": seed})
    s1 = add("KSamplerSelect", {"sampler_name": "euler_ancestral"})
    sg1 = add("ManualSigmas", {"sigmas": SIG1})
    g1 = add("LTXVDualCFGGuider", {"model": [unet, 0], "positive": [cond, 0], "negative": [cond, 1], "video_cfg": 1.0, "audio_cfg": 1.0})
    st1 = add("SamplerCustomAdvanced", {"noise": [n1, 0], "guider": [g1, 0], "sampler": [s1, 0], "sigmas": [sg1, 0], "latent_image": [av, 0]})
    sep1 = add("LTXVSeparateAVLatent", {"av_latent": [st1, 0]})
    up = add("LTXVLatentUpsampler", {"samples": [sep1, 0], "upscale_model": [ups, 0], "vae": [vae, 0]})
    inp2 = add("LTXVImgToVideoInplace", {"vae": [vae, 0], "image": [prep, 0], "latent": [up, 0], "strength": 1.0, "bypass": False})
    av2 = add("LTXVConcatAVLatent", {"video_latent": [inp2, 0], "audio_latent": [sep1, 1]})
    n2 = add("RandomNoise", {"noise_seed": seed + 1})
    s2 = add("KSamplerSelect", {"sampler_name": "euler_ancestral"})
    sg2 = add("ManualSigmas", {"sigmas": SIG2})
    g2 = add("LTXVDualCFGGuider", {"model": [unet, 0], "positive": [cond, 0], "negative": [cond, 1], "video_cfg": 1.0, "audio_cfg": 1.0})
    st2 = add("SamplerCustomAdvanced", {"noise": [n2, 0], "guider": [g2, 0], "sampler": [s2, 0], "sigmas": [sg2, 0], "latent_image": [av2, 0]})
    sep2 = add("LTXVSeparateAVLatent", {"av_latent": [st2, 0]})
    dec = add("VAEDecodeTiled", {"samples": [sep2, 0], "vae": [vae, 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 16})
    adec = add("LTXVAudioVAEDecode", {"samples": [sep2, 1], "audio_vae": [avae, 0]})
    vid = add("CreateVideo", {"images": [dec, 0], "audio": [adec, 0], "fps": float(FPS)})
    add("SaveVideo", {"video": [vid, 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"})
    return wf


def cmd_shots(tid, only=None, force=False):
    tdir, theme = theme_paths(tid)
    mv = tdir / "mv"
    sb = load_json(mv / "storyboard.json")
    logp = mv / "records" / "shots.jsonl"
    COMFY_IN.mkdir(parents=True, exist_ok=True)
    first = True
    for s in sb["shots"]:
        if only and s["id"] not in only:
            continue
        dst = mv / "shots" / f"{s['id']}.mp4"
        if dst.exists() and dst.stat().st_size > 200000 and not force:
            print(f"[shot] {tid} {s['id']} SKIP", flush=True)
            continue
        kf = mv / "keyframes" / f"{s['id']}.png"
        if not kf.exists():
            print(f"[shot] {tid} {s['id']} MISSING KEYFRAME", flush=True)
            return False
        in_name = f"mv_{tidc(tid)}_{s['id']}.png"
        shutil.copyfile(kf, COMFY_IN / in_name)
        if first:
            comfy_free(1.5)
            first = False
        wf = ltx_i2v_wf(s["motion_prompt"], sb["motion_negative"], s["ltx_seed"], in_name,
                        f"music_studio/mv/{tidc(tid)}/shot_{s['id']}")
        save_json(mv / "records" / "workflows" / f"shot_{s['id']}.json", wf)
        t0 = time.time()
        try:
            pid = comfy_submit(wf, client_id=f"mv-shot-{tid}")
            entry, el = comfy_wait(pid, timeout=1500, poll=3.0)
            out = None
            for node in entry.get("outputs", {}).values():
                for v in (node.get("videos", []) or []) + (node.get("gifs", []) or []) + (node.get("images", []) or []):
                    fn = str(v.get("filename", "")).lower()
                    if fn.endswith((".mp4", ".webm", ".mov")):
                        out = v
            if not out:
                raise RuntimeError("no video output")
            src = COMFY_OUT / out.get("subfolder", "") / out["filename"]
            shutil.copyfile(src, dst)
            rec = {"shot": s["id"], "status": "ok", "seed": s["ltx_seed"], "gen_len": GEN_LEN, "seconds": round(time.time() - t0, 1),
                   "width": W, "height": H, "fps": FPS, "model": VIDEO_MODEL_NAME, "file": str(dst), "src": str(src),
                   "prompt": s["motion_prompt"]}
            print(f"[shot] {tid} {s['id']} OK {rec['seconds']}s", flush=True)
        except Exception as e:
            rec = {"shot": s["id"], "status": "fail", "seed": s["ltx_seed"], "seconds": round(time.time() - t0, 1),
                   "error": str(e)[:1500], "prompt": s["motion_prompt"]}
            print(f"[shot] {tid} {s['id']} FAIL {str(e)[:300]}", flush=True)
        with open(logp, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if rec["status"] != "ok":
            return False
    return True


# ----------------------------------------------------------------------------- assemble
def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(sb, total_s):
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Lyric,Noto Serif SC,42,&H00FFFFFF,&H000000FF,&H00201812,&H80000000,-1,0,0,0,100,100,2,0,1,1.8,1.2,2,70,70,44,1",
        "Style: LyricSmall,Noto Serif SC,34,&H00FFFFFF,&H000000FF,&H00201812,&H80000000,-1,0,0,0,100,100,1,0,1,1.6,1.0,2,70,70,44,1",
        "Style: Title,Noto Serif SC,64,&H00FFFFFF,&H000000FF,&H00201410,&H90000000,-1,0,0,0,100,100,6,0,1,2.2,2.0,7,64,0,52,1",
        "Style: SubTitle,Noto Sans SC,22,&H00F2F2F2,&H000000FF,&H00201812,&H80000000,0,0,0,0,100,100,2,0,1,1.2,0.8,7,68,0,136,1",
        "Style: EndCard,Noto Sans SC,22,&H00FFFFFF,&H000000FF,&H00181210,&H90000000,0,0,0,0,100,100,1,0,1,1.2,1.0,2,70,70,30,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    # 片头标题（前 3.4 秒）
    t_end = min(3.4, total_s - 0.5)
    lines.append(f"Dialogue: 1,{ass_time(0.15)},{ass_time(t_end)},Title,,0,0,0,,{{\\fad(450,500)}}{sb['title_zh']}")
    lines.append(f"Dialogue: 1,{ass_time(0.35)},{ass_time(t_end)},SubTitle,,0,0,0,,{{\\fad(450,500)}}{sb['title_en']}  ·  AI 音乐工坊 示范 MV")
    # 字幕：人声主题用 ASR 对齐的 lyric_cues（只显示实际唱到的行）；器乐主题/旧分镜回退到每镜 caption
    end_t0 = max(0.0, total_s - 2.8)
    cues = sb.get("lyric_cues")
    used_cues = False
    if cues:
        used_cues = True
        for c in cues:
            cap = str(c.get("text") or "").replace("\n", " ").strip()
            if not cap:
                continue
            style = "Lyric" if len(cap) <= 18 else "LyricSmall"
            a = max(0.12, float(c.get("start_s", 0.0)))
            b = min(float(c.get("end_s", 0.0)), end_t0 - 0.12)
            if b - a < 0.35:
                continue
            lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{{\\fad(180,220)}}{cap}")
    if not used_cues:
        for s in sb["shots"]:
            cap = s["caption"].replace("\n", " ")
            style = "Lyric" if len(cap) <= 18 else "LyricSmall"
            a = s["start_s"] + 0.30
            b = min(s["end_s"] - 0.12, end_t0 - 0.15)
            if b - a < 0.5:
                continue
            lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{{\\fad(260,260)}}{cap}")
    # 片尾信息（最后 2.8 秒，两行）
    au = sb["audio"]
    tail1 = f"本地开源模型生成 · 音乐 {au['model_id']} {au.get('model_name') or ''} · 关键帧 Z-Image Turbo · 视频 LTX-2.5"
    tail2 = "AI 生成内容 · 模型许可允许免费商用（附条件）· 不保证独占版权"
    lines.append(f"Dialogue: 2,{ass_time(end_t0)},{ass_time(total_s - 0.05)},EndCard,,0,0,0,,{{\\fad(400,700)}}{tail1}\\N{{\\fs20}}{tail2}")
    return "\n".join(lines) + "\n"


def make_cover(sb, tdir, kf_path, out_jpg):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(kf_path).convert("RGB").resize((W, H), Image.LANCZOS)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # 底部渐变遮罩
    for y in range(H - 240, H):
        alpha = int(160 * ((y - (H - 240)) / 240) ** 1.2)
        d.line([(0, y), (W, y)], fill=(8, 10, 18, alpha))
    try:
        f_title = ImageFont.truetype(FONT_SERIF, 74)
        f_en = ImageFont.truetype(FONT_SANS, 26)
        f_small = ImageFont.truetype(FONT_SANS, 22)
    except Exception:
        f_title = f_en = f_small = ImageFont.load_default()
    d.text((56, H - 196), sb["title_zh"], font=f_title, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(10, 12, 20, 200))
    d.text((60, H - 100), f"{sb['title_en']}  ·  {sb['theme_id']}  ·  MV", font=f_en, fill=(255, 255, 255, 235))
    d.text((60, H - 58), f"音乐 {sb['audio']['model_id']} · 关键帧 Z-Image Turbo · 视频 LTX-2.5", font=f_small, fill=(225, 230, 240, 220))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    im.save(out_jpg, quality=92)


def make_storyboard_sheet(sb, mv, out_jpg):
    from PIL import Image, ImageDraw, ImageFont
    shots = sb["shots"]
    cols = 4
    rows = int(math.ceil(len(shots) / cols))
    tw, th = 480, 264
    label_h = 44
    sheet = Image.new("RGB", (cols * tw, rows * (th + label_h) + 56), (16, 18, 24))
    d = ImageDraw.Draw(sheet)
    try:
        f_h = ImageFont.truetype(FONT_SERIF, 30)
        f = ImageFont.truetype(FONT_SANS, 18)
    except Exception:
        f_h = f = ImageFont.load_default()
    d.text((16, 10), f"{sb['theme_id']} {sb['title_zh']} · 分镜表 ({len(shots)} 镜 / {sb['mv_spec']['total_s']:.0f}s)", font=f_h, fill=(255, 255, 255))
    for i, s in enumerate(shots):
        r, c = divmod(i, cols)
        x = c * tw
        y = 56 + r * (th + label_h)
        kp = mv / "keyframes" / f"{s['id']}.png"
        if kp.exists():
            im = Image.open(kp).convert("RGB").resize((tw, th), Image.LANCZOS)
            sheet.paste(im, (x, y))
        d.rectangle([x, y + th, x + tw, y + th + label_h], fill=(24, 27, 36))
        cap = s["caption"] if len(s["caption"]) <= 20 else s["caption"][:20] + "…"
        d.text((x + 8, y + th + 4), f"{s['id']} · {s['start_s']:.1f}–{s['end_s']:.1f}s", font=f, fill=(255, 210, 150))
        d.text((x + 8, y + th + 24), cap, font=f, fill=(235, 238, 245))
    sheet.save(out_jpg, quality=90)


def write_license_card(sb, tdir, mv):
    reg = load_json(STUDIO / "models" / "model-registry.json")
    def find(mid):
        for m in reg["models"]:
            if m["id"] == mid:
                return m
        return None
    mm = find(sb["audio"]["model_id"])
    lic = mm["license"] if mm else {}
    rs = sb["audio"].get("release_status")
    lines = [
        f"# 许可卡 · {sb['theme_id']} {sb['title']}", "",
        "## 成片", "",
        f"- 成片：`final/{sb['theme_id']}_mv.mp4`（{W}×{H} / {FPS}fps / {sb['mv_spec']['total_s']:.1f}s）",
        f"- 类型：模型级最佳配示范 MV（音乐取 best-pick 曲目精华段，非全长）",
        f"- 发布状态：**{rs}**" + ("（ACE Music V1 Flash 输出：公开下载先挂起，对比/教学可用，待许可复核或授权后放开）" if rs == "pending_review" else ""), "",
        "## 音乐", "",
        f"- 模型：{sb['audio']['model_id']} · {sb['audio'].get('model_name')}",
        f"- 权重：`{sb['audio'].get('weight_file')}`",
        f"- 许可：{lic.get('name')}（{lic.get('short')}）",
        f"- 免费商用条件：{lic.get('commercial_use')}",
        f"- 营收门槛：{lic.get('revenue_threshold')}",
        f"- 署名/标注：{lic.get('attribution')}",
        f"- 许可来源：{lic.get('source_url')}", "",
        "## 画面与工具", "",
        "- 关键帧：Z-Image Turbo（`z_image_turbo_nvfp4` + `qwen_3_4b_fp4_mixed` + `ae`；来源 `Tongyi-MAI/Z-Image-Turbo` / `Comfy-Org/z_image_turbo` 打包）；许可 **Apache-2.0**：可免费商用；若分发权重/代码须保留版权与许可声明，成片建议标注 AI 生成。",
        "- 视频：LTX-2.5 22B distilled NVFP4（`Lightricks/LTX-2.5`：transformer、gemma4 文本编码器、video/audio VAE、latent upscaler）；许可 **LTX-2.x Community License**（2026-08-11，2026-11-11 修订）：年营收低于 1000 万美元的实体可免费商用/生产使用；达到或超过 1000 万美元须先取得付费商业许可；输出权利不归 Licensor 主张，但输入、输出及后续使用由使用者负责，须遵守适用 AI 透明/标注/内容凭证等法规要求，不得移除或绕过水印/元数据/安全措施。",
        "- 字幕与合成：FFmpeg 9.0.2（GPLv3 essentials 构建，本地 CLI 工具，不随成片包分发二进制；工具许可不改变成片归属）；字幕字体 Noto Serif SC / Noto Sans SC（SIL OFL 1.1，OFL 原文随仓库 `core/fonts/` 保存）。",
        "- 质检与字幕对齐：faster-whisper-small（MIT，`Systran/faster-whisper-small`）；网页导出 mp4-muxer 5.2.2（MIT，仅工作台使用）。",
        "- 字幕文案：第 1 批主题原创分镜字幕/歌词（无第三方歌词、无歌手名、无版权旋律）", "",
        "## 对外口径与限制", "",
        "- 模型许可允许免费商用（附条件；非全部为 OSI 开源许可）+ 建议标注 AI 生成 + 不保证独占版权",
        "- 不得写“绝对无版权风险”；商用前请按各模型许可原文核对署名、营收门槛、AI 标注与服务化条款",
        "- 本卡为生成时记录摘要；许可原文快照、权重哈希与完整台账见 `models/` 与 `batches/batch-01/provenance-ledger.json`", "",
        f"_许可卡更新：{now_iso()}；成片生成与 QA 时间见 `qa.json`、`storyboard.json`、`records/`_",
    ]
    (mv / "license-card.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_assemble(tid, force=False):
    tdir, theme = theme_paths(tid)
    mv = tdir / "mv"
    sb = load_json(mv / "storyboard.json")
    if sb.get("vocal") and not sb.get("lyric_cues"):
        sb = sync_vocal_lyrics(tid)
    shots = sb["shots"]
    total_s = sb["mv_spec"]["total_s"]
    tmp = mv / "tmp"; tmp.mkdir(exist_ok=True)
    # 1) trim each shot
    concat_list = []
    for s in shots:
        src = mv / "shots" / f"{s['id']}.mp4"
        if not src.exists():
            raise RuntimeError(f"missing shot {src}")
        out = tmp / f"{s['id']}_trim.mp4"
        vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p"
        rc, o, e = ffmpeg_run(["-i", str(src), "-an", "-vf", vf, "-frames:v", str(s["target_frames"]),
                               "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-y", str(out)], timeout=300)
        if rc != 0:
            raise RuntimeError(f"trim fail {s['id']}: {e[-500:]}")
        concat_list.append(f"file '{out.as_posix()}'")
    (tmp / "concat.txt").write_text("\n".join(concat_list) + "\n", encoding="utf-8")
    base = tmp / "base.mp4"
    rc, o, e = ffmpeg_run(["-f", "concat", "-safe", "0", "-i", str(tmp / "concat.txt"), "-c", "copy", "-y", str(base)], timeout=600)
    if rc != 0:
        raise RuntimeError("concat fail: " + e[-500:])
    # 2) subtitles + audio
    ass_path = mv / "subs.ass"
    ass_path.write_text(build_ass(sb, total_s), encoding="utf-8")
    out_final = mv / "final" / f"{tid}_mv.mp4"
    audio_path = tdir / sb["audio"]["source_wav"]
    fade_start = max(0.0, total_s - 1.8)
    # 2b) excerpt loudness guard: the MV only uses the first total_s seconds of the master,
    #     which for some tracks (e.g. EDM intro) is quieter than the whole-track -16 LUFS.
    #     If the excerpt (with fade-out) is outside the QA window (-16 ± 1.2 LU), apply a static gain.
    I, TP, gain_db, use_lim, gain_list = 0.0, 0.0, 0.0, False, []

    def _sim(g, lim):
        chain = f"[0:a]atrim=0:{total_s:.3f},volume={g}dB," + ("alimiter=limit=0.891:level=disabled:attack=5:release=50:latency=1," if lim else "") + \
                f"afade=t=out:st={fade_start:.2f}:d=1.8,aresample=48000,ebur128=peak=true:framelog=quiet"
        rc_, o_, e_ = ffmpeg_run(["-hide_banner", "-nostats", "-i", str(audio_path), "-filter_complex", chain, "-f", "null", "-"], timeout=300)
        mi, mp = re.search(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", e_, re.S), re.search(r"Peak:\s+(-?\d+(?:\.\d+)?)\s+dBFS", e_, re.S)
        return (float(mi.group(1)) if mi else 0.0), (float(mp.group(1)) if mp else 0.0)

    I, TP = _sim(0.0, False)
    if abs(I + 16.0) > 1.2:
        want = -16.0 - I
        if TP + want <= -1.0:
            gain_db = round(want, 2)
        else:
            # peaks prevent a pure static gain -> static gain + true-peak limiter, iterate gain on the simulated chain
            use_lim = True
            g = round(want, 2)
            for _ in range(5):
                gain_list.append(g)
                Is, _tp = _sim(g, True)
                if abs(Is + 16.0) <= 0.3:
                    break
                g = round(g + (-16.0 - Is), 2)
            gain_db = g
        print(f"[assemble] {tid} excerpt I={I:.1f} LUFS TP={TP:.1f} dBFS -> static gain {gain_db:+.2f} dB"
              + (f" + alimiter TP<=-1.0 (iter {gain_list})" if use_lim else " (target -16, TP<=-1.0)"), flush=True)
    vol = (f"volume={gain_db}dB," + ("alimiter=limit=0.891:level=disabled:attack=5:release=50:latency=1," if use_lim else "")) if (gain_db or use_lim) else ""
    fc = (f"[0:v]ass='{ff_esc(ass_path)}':fontsdir='{ff_esc(FONTS_DIR)}',"
          f"fade=t=in:st=0:d=0.6,fade=t=out:st={max(0.0, total_s - 0.9):.2f}:d=0.9[v];"
          f"[1:a]atrim=0:{total_s:.3f},{vol}afade=t=out:st={fade_start:.2f}:d=1.8,aresample=48000[a]")
    rc, o, e = ffmpeg_run(["-i", str(base), "-i", str(audio_path), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
                           "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart",
                           "-t", f"{total_s:.3f}", "-y", str(out_final)], timeout=1200)
    if rc != 0:
        raise RuntimeError("final mux fail: " + e[-800:])
    # 3) cover & storyboard sheet
    cover_src = mv / "keyframes" / "s07.png"
    if not cover_src.exists():
        cover_src = mv / "keyframes" / "s01.png"
    make_cover(sb, tdir, cover_src, mv / "final" / "cover.jpg")
    make_storyboard_sheet(sb, mv, mv / "final" / "storyboard.jpg")
    write_license_card(sb, tdir, mv)
    print(f"[assemble] {tid} -> {out_final}", flush=True)
    return out_final


def cmd_qa(tid):
    tdir, theme = theme_paths(tid)
    mv = tdir / "mv"
    sb = load_json(mv / "storyboard.json")
    final = mv / "final" / f"{tid}_mv.mp4"
    checks, details = {}, {}
    checks["final_exists"] = final.exists() and final.stat().st_size > 500000
    if checks["final_exists"]:
        ok_dec, err = check_decode_integrity(final)
        checks["decode_ok"] = ok_dec
        details["decode_error"] = err
        r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(final)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        m = re.search(r"Video: (\w+).*?, (\d+)x(\d+)", r)
        details["video"] = {"codec": m.group(1) if m else None, "width": int(m.group(2)) if m else None, "height": int(m.group(3)) if m else None}
        m = re.search(r"(\d+(?:\.\d+)?) fps", r)
        details["video"]["fps"] = float(m.group(1)) if m else None
        m = re.search(r"Audio: (\w+).*?, (\d+) Hz, ([^,]+)", r)
        details["audio"] = {"codec": m.group(1) if m else None, "sample_rate": int(m.group(2)) if m else None, "layout": m.group(3) if m else None}
        dur = media_duration(final)
        details["duration_s"] = round(dur, 3) if dur else None
        checks["resolution_1280x704"] = details["video"]["width"] == W and details["video"]["height"] == H
        checks["fps_24"] = details["video"]["fps"] == 24.0
        checks["has_audio_aac_48k"] = details["audio"]["codec"] == "aac" and details["audio"]["sample_rate"] == 48000
        checks["duration_within_0.6s"] = dur is not None and abs(dur - sb["mv_spec"]["total_s"]) <= 0.6
        l = measure_loudness(final)
        details["audio_lufs"] = l["lufs"]; details["audio_true_peak"] = l["true_peak"]
        checks["audio_loudness_ok"] = l["lufs"] is not None and abs(l["lufs"] - TARGET_LUFS) <= 1.2
    checks["cover_exists"] = (mv / "final" / "cover.jpg").exists()
    checks["storyboard_exists"] = (mv / "storyboard.md").exists() and (mv / "final" / "storyboard.jpg").exists()
    checks["license_card_exists"] = (mv / "license-card.md").exists()
    checks["all_keyframes"] = all((mv / "keyframes" / f"{s['id']}.png").exists() for s in sb["shots"])
    checks["all_shots"] = all((mv / "shots" / f"{s['id']}.mp4").exists() for s in sb["shots"])
    checks["subs_ass"] = (mv / "subs.ass").exists()
    status = "pass" if all(checks.values()) else "fail"
    qa = {"theme_id": tid, "status": status, "checks": checks, "failed": [k for k, v in checks.items() if not v],
          "details": details, "spec": sb["mv_spec"], "checked_at": now_iso(), "file": str(final),
          "size_mb": round(final.stat().st_size / 1048576, 2) if final.exists() else None}
    save_json(mv / "qa.json", qa)
    print(f"[qa] {tid} {status.upper()} {qa['failed']} dur={details.get('duration_s')} lufs={details.get('audio_lufs')}", flush=True)
    return qa


def cmd_all(tid, force=False):
    cmd_setup(tid, force=force)
    ok = cmd_keyframes(tid, force=force)
    if not ok:
        cmd_qa(tid)
        return False
    ok = cmd_shots(tid, force=force)
    if not ok:
        cmd_qa(tid)
        return False
    cmd_assemble(tid, force=force)
    qa = cmd_qa(tid)
    return qa["status"] == "pass"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "sync-lyrics", "keyframes", "shots", "assemble", "qa", "all"])
    ap.add_argument("--theme")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--shots", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    tids = plan_tids() if a.all else [a.theme]
    if not tids or tids == [None]:
        ap.error("--theme or --all required")
    only = set(x.strip() for x in a.shots.split(",") if x.strip()) or None
    for tid in tids:
        if a.cmd == "setup":
            cmd_setup(tid, a.force)
        elif a.cmd == "sync-lyrics":
            sync_vocal_lyrics(tid, force_lc=a.force)
        elif a.cmd == "keyframes":
            cmd_keyframes(tid, only, a.force)
        elif a.cmd == "shots":
            cmd_shots(tid, only, a.force)
        elif a.cmd == "assemble":
            cmd_assemble(tid, a.force)
        elif a.cmd == "qa":
            cmd_qa(tid)
        elif a.cmd == "all":
            ok = cmd_all(tid, a.force)
            print(f"[all] {tid} {'PASS' if ok else 'FAIL'}", flush=True)


if __name__ == "__main__":
    main()