# -*- coding: utf-8 -*-
"""Step 05 · Animate each keyframe with LTX-2.5 22B distilled NVFP4 (two-stage, 24 fps, 8n+1 frames).

Per shot (index i, id sXX):
  seed_base = 202618300 + i*7 ; seed_refine = seed_base + 1 ; length = shot["gen_len"] (8n+1, >= target_frames)
  keyframe is copied to <COMFYUI_DIR>/input/shanfeng_kf_sXX.png (LoadImage)
  prompt = STYLE + shot["motion"] + " Audio: soft natural ambience only, gentle wind and distant birds, no music, no dialogue, no singing."
  Stage A: LTXVImgToVideo 960×544, length, strength 1.0 + LTXVEmptyLatentAudio -> LTXVConcatAVLatent
           LTXVDualCFGGuider(video_cfg=audio_cfg=1.0) + ManualSigmas(9 values = 8 steps) + euler_ancestral
  Upsample: LTXVLatentUpsampler ×2 (ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0)
  Stage B: ManualSigmas(0.85, 0.7250, 0.4219, 0.0 = 3 steps), noise_seed = seed_refine
  Decode: VAEDecodeTiled(512/64/64/16) + LTXVAudioVAEDecode -> CreateVideo(24 fps) -> SaveVideo
Outputs:
  outputs/shots/sXX.mp4 (1920×1088, with LTX native ambience audio — video stream is what the MV uses)
  outputs/records/shots_log.jsonl
Measured on RTX 5090 Laptop 24 GB: 3619.1 s total for 24 shots (1.31 s/frame average, 54–331 s per shot).

Usage:
    python 05_gen_shots.py                  # all 24 shots (resume-friendly)
    python 05_gen_shots.py s01 s24          # selected shots
    python 05_gen_shots.py --force          # regenerate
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
from shots_data import SHOTS

BASE = cfg.COMFYUI_URL
KF_DIR = str(cfg.KF_DIR)
IN_DIR = str(cfg.COMFYUI_INPUT)
SHOT_DIR = str(cfg.SHOTS_DIR)
LOG = str(cfg.REC_DIR / "shots_log.jsonl")

STYLE = (
    "Photorealistic cinematic nature music video shot, lush pristine Chinese mountain countryside, rich natural colors, crisp detail, "
    "smooth realistic motion, gentle wind, volumetric sunlight, fine film grain, one continuous shot, no cuts, no people, no humans, "
    "no text, no subtitles, no watermark. ")
NEG = (
    "cartoon, anime, 3d render, video game, illustration, painting, plastic, low quality, blurry, distorted, deformed, extra objects, "
    "people, person, human, hands, crowd, jump cut, scene change, camera shake, sudden zoom, morphing, text, subtitles, watermark, logo")


def build(shot):
    name = shot["id"]
    length = shot["gen_len"]
    motion = shot["motion"]
    prompt = STYLE + motion + " Audio: soft natural ambience only, gentle wind and distant birds, no music, no dialogue, no singing."
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "ltx-2.5-22b-distilled-transformer-nvfp4.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", "type": "ltxv", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": NEG}},
        "7": {"class_type": "LTXVConditioning", "inputs": {"positive": ["5", 0], "negative": ["6", 0], "frame_rate": 24}},
        "8": {"class_type": "LoadImage", "inputs": {"image": "shanfeng_kf_" + name + ".png"}},
        "9": {"class_type": "LTXVImgToVideo", "inputs": {"positive": ["7", 0], "negative": ["7", 1], "vae": ["3", 0], "image": ["8", 0], "width": 960, "height": 544, "length": length, "batch_size": 1, "strength": 1.0}},
        "10": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"frames_number": length, "frame_rate": 24, "batch_size": 1, "audio_vae": ["4", 0]}},
        "11": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["9", 2], "audio_latent": ["10", 0]}},
        "12": {"class_type": "RandomNoise", "inputs": {"noise_seed": 0}},
        "13": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
        "14": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}},
        "15": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["1", 0], "positive": ["9", 0], "negative": ["9", 1], "video_cfg": 1.0, "audio_cfg": 1.0}},
        "16": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["12", 0], "guider": ["15", 0], "sampler": ["13", 0], "sigmas": ["14", 0], "latent_image": ["11", 0]}},
        "17": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["16", 0]}},
        "18": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}},
        "19": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["17", 0], "upscale_model": ["18", 0], "vae": ["3", 0]}},
        "20": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["19", 0], "audio_latent": ["17", 1]}},
        "21": {"class_type": "RandomNoise", "inputs": {"noise_seed": 1}},
        "22": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
        "23": {"class_type": "ManualSigmas", "inputs": {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}},
        "24": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["1", 0], "positive": ["9", 0], "negative": ["9", 1], "video_cfg": 1.0, "audio_cfg": 1.0}},
        "25": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["21", 0], "guider": ["24", 0], "sampler": ["22", 0], "sigmas": ["23", 0], "latent_image": ["20", 0]}},
        "26": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["25", 0]}},
        "27": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["26", 0], "vae": ["3", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 16}},
        "28": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["26", 1], "audio_vae": ["4", 0]}},
        "29": {"class_type": "CreateVideo", "inputs": {"images": ["27", 0], "audio": ["28", 0], "fps": 24}},
        "30": {"class_type": "SaveVideo", "inputs": {"video": ["29", 0], "filename_prefix": "shanfeng_mv/shots/" + name, "format": "auto", "codec": "auto"}},
    }, prompt


def run(idx, shot, force=False):
    name = shot["id"]
    length = shot["gen_len"]
    dst = os.path.join(SHOT_DIR, name + ".mp4")
    if os.path.exists(dst) and os.path.getsize(dst) > 200000 and not force:
        print("SKIP", name, flush=True)
        return True
    kf = os.path.join(KF_DIR, name + ".png")
    if not os.path.exists(kf):
        print("MISSING_KEYFRAME", name, "(run 04_gen_keyframes.py first)", flush=True)
        return False
    os.makedirs(IN_DIR, exist_ok=True)
    shutil.copyfile(kf, os.path.join(IN_DIR, "shanfeng_kf_" + name + ".png"))
    seed = 202618300 + idx * 7
    wf, prompt = build(shot)
    wf["12"]["inputs"]["noise_seed"] = seed
    wf["21"]["inputs"]["noise_seed"] = seed + 1
    payload = json.dumps({"prompt": wf, "client_id": "shanfeng-mv-shot-" + name}).encode()
    req = urllib.request.Request(BASE + "/prompt", data=payload, headers={"Content-Type": "application/json"})
    t = time.time()
    try:
        pid = json.load(urllib.request.urlopen(req, timeout=30))["prompt_id"]
    except urllib.error.HTTPError as e:
        print("HTTP_FAIL", name, e.code, e.read().decode("utf-8", "replace")[:1500], flush=True)
        return False
    except urllib.error.URLError as e:
        print("COMFYUI_UNREACHABLE", BASE, e, flush=True)
        return False
    print("START", name, "len", length, "pid", pid, flush=True)
    last = 0
    while True:
        try:
            h = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=20))
        except Exception:
            h = {}
        if pid in h:
            e = h[pid]
            st = e.get("status", {}).get("status_str")
            out = None
            for node in e.get("outputs", {}).values():
                for v in node.get("videos", []) or node.get("gifs", []) or node.get("images", []) or []:
                    if str(v.get("filename", "")).lower().endswith((".mp4", ".webm", ".mov")):
                        out = v
            dt = round(time.time() - t, 1)
            print("DONE", name, st, f"{dt}s", out, flush=True)
            if st != "success":
                print(json.dumps(e.get("status", {}).get("messages", []), ensure_ascii=False)[:1500], flush=True)
                return False
            if not out:
                print("NO_VIDEO_OUTPUT", json.dumps(e.get("outputs", {}), ensure_ascii=False)[:800], flush=True)
                return False
            src = os.path.join(str(cfg.COMFYUI_OUTPUT), out.get("subfolder", ""), out["filename"])
            shutil.copyfile(src, dst)
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps({"shot": name, "seed": seed, "length": length, "target_frames": shot["target_frames"], "seconds": dt,
                                    "width": 1920, "height": 1088, "file": dst, "source": src, "prompt": prompt}, ensure_ascii=False) + "\n")
            return True
        el = time.time() - t
        if el - last > 60:
            last = el
            print(f"[{name} {el:.0f}s]", flush=True)
        if el > 1500:
            print("TIMEOUT", name, flush=True)
            return False
        time.sleep(3)


if __name__ == "__main__":
    cfg.ensure_dirs()
    args = sys.argv[1:]
    force = "--force" in args
    names = [a for a in args if not a.startswith("--")]
    for i, s in enumerate(SHOTS):
        if names and s["id"] not in names:
            continue
        if not run(i, s, force):
            print("STOPPED at", s["id"], "(fix the issue, then rerun; finished shots will be skipped)", flush=True)
            sys.exit(1)