# -*- coding: utf-8 -*-
"""Step 01 · Generate 《山风跑过的地方》 candidates with local YuE2-3B INT8 via ComfyUI API.

The song definition (style prompt + lyrics + 3 seeds) is loaded from data/song01.json.
For each seed this script runs the same two-node YuE2 graph used for the MV:
  CheckpointLoaderSimple(yue2) -> YuE2GenerateABC(full) -> YuE2GenerateMusic(full)
  -> EmptyYuE2LatentAudio -> KSampler(32 steps, dpm_2/sgm_uniform, cfg 1.0) -> VAEDecodeAudio
  -> SaveAudioAdvanced(FLAC) + PreviewAny(ABC text)
Outputs:
  outputs/music/s01_seed<seed>.flac            raw YuE2 render (48 kHz stereo)
  outputs/music/s01_seed<seed>_preview.mp3     loudness-normalised preview (320 kbps)
  outputs/records/s01_seed<seed>.abc.txt       generated ABC score
  outputs/records/song_records.json            cumulative generation record

Usage:
    python 01_gen_song_yue2.py                 # all 3 seeds of song 01
    python 01_gen_song_yue2.py --seed 20262001 # a single seed
    python 01_gen_song_yue2.py --force         # regenerate even if the FLAC exists
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg

HOST = cfg.COMFYUI_URL
COMFY_OUT = str(cfg.COMFYUI_OUTPUT)
FFMPEG = cfg.FFMPEG


def post(path, data=None, raw=False, timeout=180):
    body = json.dumps(data).encode() if data is not None else b"{}"
    req = urllib.request.Request(HOST + path, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        txt = r.read().decode()
    return txt if raw else json.loads(txt)


def get(path, timeout=60):
    with urllib.request.urlopen(HOST + path, timeout=timeout) as r:
        return json.loads(r.read().decode())


def free():
    try:
        post("/free", {"unload_models": True, "free_memory": True}, raw=True)
        time.sleep(3)
    except Exception as e:
        print("free warn:", e, flush=True)


def wf_yue2(song, seed, prefix):
    """Exact YuE2 workflow used for the MV song (32 steps, full mode, FLAC output)."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "yue2_3b_int8_convrot.safetensors"}},
        "2": {"class_type": "YuE2GenerateABC", "inputs": {
            "clip": ["1", 1], "style": song["style_prompt"], "lyrics": song["lyrics_block"], "seed": seed, "mode": "full",
            "max_abc_tokens": 8192, "temperature": 0.7, "top_p": 0.9, "top_k": 30,
            "repetition_penalty": 1.005, "penalty_window": 100}},
        "3": {"class_type": "YuE2GenerateMusic", "inputs": {
            "clip": ["1", 1], "style": song["style_prompt"], "lyrics": song["lyrics_block"], "abc": ["2", 0], "seed": seed,
            "mode": "full", "max_duration": song.get("requested_max_seconds", 120.0), "temperature": 1.0, "top_p": 0.95,
            "top_k": 100, "repetition_penalty": 1.2, "cfg_scale": 1.0}},
        "4": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["3", 0]}},
        "5": {"class_type": "EmptyYuE2LatentAudio", "inputs": {"seconds": ["3", 1], "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {
            "model": ["1", 0], "seed": seed, "steps": 32, "cfg": 1.0,
            "sampler_name": "dpm_2", "scheduler": "sgm_uniform",
            "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0], "denoise": 1.0}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["7", 0], "filename_prefix": prefix, "format": "flac"}},
        "9": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }


def submit(w, client_id, timeout=1200):
    res = post("/prompt", {"prompt": w, "client_id": client_id})
    if res.get("node_errors"):
        raise RuntimeError("node_errors: " + json.dumps(res["node_errors"], ensure_ascii=False)[:3000])
    pid = res["prompt_id"]
    t0 = time.time()
    last = 0
    while time.time() - t0 < timeout:
        time.sleep(3)
        if time.time() - last > 30:
            print(f"    ... waiting {pid} ({time.time() - t0:.0f}s)", flush=True)
            last = time.time()
        h = get(f"/history/{pid}")
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") != "success":
                raise RuntimeError("status: " + json.dumps(st, ensure_ascii=False)[:3000])
            audio_path = None
            abc_text = None
            for node_id, node_out in h[pid].get("outputs", {}).items():
                for item in node_out.get("audio", []) or []:
                    if item.get("filename"):
                        audio_path = os.path.join(COMFY_OUT, item.get("subfolder", ""), item["filename"])
                if node_id == "9":
                    for txt in node_out.get("text", []) or []:
                        abc_text = str(txt)
            if not audio_path:
                raise RuntimeError("no audio output: " + json.dumps(h[pid].get("outputs", {}), ensure_ascii=False)[:1500])
            return audio_path, time.time() - t0, abc_text
    raise RuntimeError("timeout")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, action="append", help="limit to specific seed(s); default = all 3 seeds from data/song01.json")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    cfg.ensure_dirs()
    song = json.loads((cfg.DATA_DIR / "song01.json").read_text(encoding="utf-8"))
    seeds = args.seed or [c["seed"] for c in song["candidates"]]
    rec_path = cfg.REC_DIR / "song_records.json"
    records = json.loads(rec_path.read_text(encoding="utf-8")) if rec_path.exists() else {}

    free()
    for seed in seeds:
        slug = f"s01_seed{seed}"
        flac = cfg.MUSIC_DIR / f"{slug}.flac"
        mp3 = cfg.MUSIC_DIR / f"{slug}_preview.mp3"
        abc_path = cfg.REC_DIR / f"{slug}.abc.txt"
        if flac.exists() and flac.stat().st_size > 200_000 and records.get(slug, {}).get("status") == "ok" and not args.force:
            print("SKIP", slug, flush=True)
            continue
        prefix = f"shanfeng_mv/song/s01/{slug}"
        print(f"== START {slug} {song['title']} max_duration={song.get('requested_max_seconds', 120.0)}s", flush=True)
        try:
            src, sec, abc = submit(wf_yue2(song, seed, prefix), f"shanfeng-mv-{slug}", timeout=1200)
            shutil.copy2(src, flac)
            if abc:
                abc_path.write_text(abc, encoding="utf-8")
            subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(flac),
                            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-codec:a", "libmp3lame", "-b:a", "320k", str(mp3)], check=True)
            records[slug] = {
                "song_id": "s01", "title": song["title"], "seed": seed, "status": "ok",
                "generation_sec": round(sec, 1), "model": "YuE2-3B (INT8)", "license": "CC BY-NC 4.0",
                "requested_sec": song.get("requested_max_seconds", 120.0), "style": song["style_prompt"], "lyrics": song["lyrics_block"],
                "flac": str(flac), "mp3": str(mp3), "source_comfy": src, "abc_file": str(abc_path) if abc else None,
                "steps": 32, "sampler": "dpm_2/sgm_uniform", "mode": "full", "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            print(f"== OK {slug} {sec:.1f}s -> {flac}", flush=True)
        except Exception as e:
            print(f"== FAIL {slug}: {str(e)[:2000]}", flush=True)
            records[slug] = {"song_id": "s01", "title": song["title"], "seed": seed, "status": "fail", "error": str(e)[:2000]}
        rec_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()