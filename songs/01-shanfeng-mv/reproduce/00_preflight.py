# -*- coding: utf-8 -*-
"""Step 00 · Preflight: inspect Python deps, ffmpeg, fonts, ComfyUI and model weights.

Usage:
    python 00_preflight.py
Exit code 0 = ready for the generation steps (warnings allowed), 1 = hard blocker.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg

MODEL_CHECKS = [
    ("Qwen-Image 2.1 Base", ["diffusion_models/qwen_image_2.1_int8_convrot.safetensors", "unet/qwen_image_2.1_int8_convrot.safetensors"]),
    ("Qwen3-VL 8B encoder", ["text_encoders/qwen3vl_8b_int8_convrot.safetensors", "clip/qwen3vl_8b_int8_convrot.safetensors"]),
    ("Qwen-Image VAE", ["vae/qwen_image_2.1_vae_bf16.safetensors"]),
    ("LTX-2.5 22B NVFP4", ["diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors", "unet/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors"]),
    ("Gemma 4 12B (LTX)", ["text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", "clip/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"]),
    ("LTX video VAE", ["vae/ltx-2.5-video-vae-bf16.safetensors"]),
    ("LTX audio VAE", ["vae/ltx-2.5-audio-vae-bf16.safetensors"]),
    ("LTX ×2 upsampler", ["latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"]),
    ("YuE2-3B INT8", ["checkpoints/yue2_3b_int8_convrot.safetensors"]),
]


def find_weight(rel_candidates):
    for root in (cfg.COMFYUI_DIR, Path(r"C:\comfyui-models"), cfg.REPO_ROOT / "models"):
        for rel in rel_candidates:
            p = root / rel
            if p.exists():
                return p
    return None


def main():
    ok = True
    print("=" * 72)
    print("local-ai-lyrics-song-music-mv-pipeline · preflight")
    print("=" * 72)
    cfg.print_config()

    # Python & packages
    ver = sys.version_info
    print(f"\n[Python] {sys.version.split()[0]}")
    if ver < (3, 10):
        print("  FAIL: Python >= 3.10 required")
        ok = False
    for mod in ("PIL", "numpy"):
        try:
            m = __import__(mod)
            print(f"  OK  {mod} {getattr(m, '__version__', '?')}")
        except Exception as e:
            print(f"  FAIL {mod}: {e}")
            ok = False

    # ffmpeg
    try:
        r = subprocess.run([cfg.FFMPEG, "-version"], capture_output=True, text=True)
        first = (r.stdout or r.stderr).splitlines()[0]
        print(f"[ffmpeg] OK  {first}")
    except Exception as e:
        print(f"[ffmpeg] FAIL {cfg.FFMPEG}: {e}")
        ok = False

    # fonts
    print("[fonts]")
    for label, p in (("SIMKAI (楷体)", cfg.SIMKAI), ("MSYH (微软雅黑)", cfg.MSYH), ("MSYHBD (粗体)", cfg.MSYHB)):
        exists = Path(p).exists()
        print(f"  {'OK  ' if exists else 'FAIL'} {label}: {p}")
        if not exists:
            ok = False
            print("       set SIMKAI_FONT / MSYH_FONT / MSYHBD_FONT or config.local.json")

    # assets / records
    print("[repo assets]")
    for label, p in (("song01 FLAC", cfg.ASSETS_DIR / "audio" / "song01_final.flac"),
                     ("ASR timestamp JSON", cfg.RECORDS_DIR / "music" / "asr_s01_seed20262001.json"),
                     ("shotlist JSON", cfg.DATA_DIR / "shotlist.json"),
                     ("overlay_engine.py", cfg.HERE / "overlay_engine.py"),
                     ("shots_data.py", cfg.HERE / "shots_data.py")):
        e = Path(p).exists()
        print(f"  {'OK  ' if e else 'MISS'} {label}: {p}")
        if not e:
            ok = False
    print(f"  active SONG_FLAC -> {cfg.SONG_FLAC}")
    print(f"  active ASR_JSON  -> {cfg.ASR_JSON}")

    # disk
    try:
        usage = shutil.disk_usage(cfg.OUTPUTS.parent if cfg.OUTPUTS.parent.exists() else cfg.REPO_ROOT)
        print(f"[disk] free {usage.free / 1024**3:.1f} GiB at {cfg.OUTPUTS.parent} (>= 25 GiB recommended for full run)")
    except Exception:
        pass

    # model files (warning only: ComfyUI may use extra_model_paths.yaml / other disks)
    print("[model weights] (warning only; check ComfyUI extra_model_paths.yaml if MISS)")
    missing = []
    for name, cands in MODEL_CHECKS:
        p = find_weight(cands)
        if p:
            print(f"  OK   {name:<24} {p}")
        else:
            missing.append(name)
            print(f"  MISS {name:<24} expected one of: {', '.join(cands)}")
    if missing:
        print("  NOTE: if ComfyUI reads weights from another root, edit MODEL_CHECKS or ignore this section.")

    # ComfyUI API
    try:
        with urllib.request.urlopen(cfg.COMFYUI_URL + "/system_stats", timeout=4) as r:
            st = json.loads(r.read().decode())
        sysinfo = st.get("system", {})
        print(f"[ComfyUI] OK  {cfg.COMFYUI_URL}  ram={sysinfo.get('ram_free', '?')}  python={sysinfo.get('python_version', '?')[:60]}")
    except Exception as e:
        print(f"[ComfyUI] WARN cannot reach {cfg.COMFYUI_URL}: {e}")
        print("          start ComfyUI first if you plan to run steps 01 / 04 / 05")

    print("\nRESULT:", "READY (warnings possible)" if ok else "BLOCKED (fix FAIL items above)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())