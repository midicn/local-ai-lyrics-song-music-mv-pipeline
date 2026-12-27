# -*- coding: utf-8 -*-
"""Step 04 · Generate 24 photorealistic 1920×1088 keyframes with local Qwen-Image 2.1 Base (INT8, text-only).

Per shot: prompt = shot["scene"] + STYLE ; negative = NEG ; 25 steps, euler/simple, cfg 1.0, seed = 202618200 + index.
Workflow (ComfyUI 0.49.1 built-in nodes):
  UNETLoader(qwen_image_2.1_int8_convrot) + CLIPLoader(qwen3vl_8b, type=qwen_image) + VAELoader(qwen vae)
  -> TextEncodeQwenImage21(prompt, negative_prompt, resolution=1024, images={}, vae)
  -> EmptyLatentImage(1920×1088) -> KSampler -> VAEDecode -> SaveImage

Outputs:
  outputs/keyframes/sXX.png
  outputs/records/kf_log.jsonl

Usage:
    python 04_gen_keyframes.py                 # all 24 shots (resume-friendly: existing PNG >200 KB is skipped)
    python 04_gen_keyframes.py s03 s07         # only selected shots
    python 04_gen_keyframes.py --force         # regenerate everything / selected shots
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from shots_data import SHOTS, W, H

BASE = cfg.COMFYUI_URL
COMFY_OUT = str(cfg.COMFYUI_OUTPUT)
OUT_PREFIX = "shanfeng_mv/kf"
STEPS = 25

STYLE = (
    "Ultra-detailed photorealistic cinematic 16:9 widescreen landscape film still, shot on a full-frame cinema camera with a 24mm lens, "
    "breathtaking pristine Chinese mountain countryside, lush greens and warm golden sunlight, volumetric light, rich atmospheric depth, "
    "crisp natural detail, fine film grain, natural vivid color grading, National Geographic documentary quality, "
    "no people, no human figures, no text, no letters, no subtitles, no watermark, no logo. ")
NEG = (
    "person, people, human, figure, silhouette, crowd, hands, face, text, letters, subtitle, watermark, logo, cartoon, anime, "
    "illustration, painting, 3d render, CGI, lowres, blurry, oversaturated, deformed, distorted, frame border, split image, collage")


def build_wf(prompt, seed, prefix):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors", "type": "qwen_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "4": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["2", 0], "prompt": prompt, "negative_prompt": NEG, "resolution": 1024, "images": {}, "vae": ["3", 0]}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["4", 1], "latent_image": ["5", 0], "seed": seed, "steps": STEPS, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "11": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["3", 0]}},
        "12": {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": prefix}},
    }


def submit_wait(wf, timeout=600):
    payload = json.dumps({"prompt": wf, "client_id": "shanfeng-mv-kf"}).encode()
    req = urllib.request.Request(BASE + "/prompt", data=payload, headers={"Content-Type": "application/json"})
    t = time.time()
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        return None, "SUBMIT_FAIL HTTP %s: %s" % (e.code, e.read().decode()[:1500]), 0
    except urllib.error.URLError as e:
        return None, "COMFYUI_UNREACHABLE %s: %s" % (BASE, e), 0
    pid = resp["prompt_id"]
    while True:
        if time.time() - t > timeout:
            return None, "TIMEOUT pid=%s" % pid, time.time() - t
        try:
            h = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=20))
        except Exception:
            h = {}
        if pid in h:
            e = h[pid]
            st = e.get("status", {})
            outs = []
            for node in e.get("outputs", {}).values():
                for im in node.get("images", []) or []:
                    outs.append(im)
            if st.get("status_str") != "success":
                return None, "EXEC_FAIL: " + json.dumps(st.get("messages", []), ensure_ascii=False)[:1500], time.time() - t
            if not outs:
                return None, "NO_OUTPUT", time.time() - t
            return outs[0], None, time.time() - t
        time.sleep(1.5)


def main():
    cfg.ensure_dirs()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    sel = set(args) if args else None
    rec_path = cfg.REC_DIR / "kf_log.jsonl"
    for idx, s in enumerate(SHOTS):
        name = s["id"]
        if sel and name not in sel:
            continue
        dst = str(cfg.KF_DIR / (name + ".png"))
        if os.path.exists(dst) and os.path.getsize(dst) > 200000 and not force:
            print("SKIP", name, flush=True)
            continue
        seed = 202618200 + idx
        prompt = s["scene"] + " " + STYLE
        print(f"== START {name} seed={seed} {W}x{H}", flush=True)
        out, err, secs = submit_wait(build_wf(prompt, seed, f"{OUT_PREFIX}/{name}"))
        if err:
            print(f"== FAIL {name}: {err}", flush=True)
            with open(rec_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"shot": name, "seed": seed, "status": "fail", "error": err, "prompt": prompt}, ensure_ascii=False) + "\n")
        else:
            src = os.path.join(COMFY_OUT, out.get("subfolder", ""), out["filename"])
            shutil.copyfile(src, dst)
            print(f"== OK {name} {secs:.1f}s -> {dst}", flush=True)
            with open(rec_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"shot": name, "seed": seed, "status": "ok", "seconds": round(secs, 1), "width": W, "height": H, "steps": STEPS,
                                    "model": "Qwen-Image 2.1 Base (int8)", "file": dst, "source": src, "prompt": prompt, "negative_prompt": NEG}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()