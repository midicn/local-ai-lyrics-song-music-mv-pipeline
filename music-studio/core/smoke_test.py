# -*- coding: utf-8 -*-
"""
smoke_test.py — Step 2 四模型冒烟测试：ace-step-1-5-xl-turbo/minimax-music-3/ace-music-v1-flash/stable-audio-3-medium-base Base 各生成 12 s 器乐，
落盘 raw.flac / master.wav / music_320k.mp3 / recipe.json 并执行客观 QA。
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc
from workflows import build_workflow
from qa_audio import evaluate_track

SMOKE_DIR = sc.STUDIO / "smoke"
SEED = 20261229
DURATION = 12.0
PROMPT = ("Warm lo-fi hip-hop instrumental, 78 BPM, C major. Mellow electric piano chords, soft vinyl crackle, "
          "gentle round bass, laid-back boom-bap drums, subtle tape warmth. Pure instrumental, no vocals, no singing, no lyrics.")
REQUIRED_RECIPE = ["theme_id", "model_id", "weight_file", "license_snapshot", "prompt_master", "prompt_sent", "lyrics",
                   "seed", "bpm", "keyscale", "duration_requested", "duration_actual", "native_sample_rate", "steps",
                   "cfg", "sampler", "prompt_id", "elapsed_s", "lufs", "true_peak", "qa", "release_status"]
REQUIRED_NODES = ["UNETLoader", "DualCLIPLoader", "TextEncodeAceStepAudio1.5", "EmptyAceStep1.5LatentAudio",
                  "ModelSamplingAuraFlow", "KSampler", "VAEDecodeAudio", "CLIPLoader", "MiniMaxMusic3TextEncode",
                  "EmptyMiniMaxMusic3LatentAudio", "VAEDecodeAudioTiled", "CheckpointLoaderSimple",
                  "TextEncodeAceMusicFlash", "SampleAceMusicFlash", "EmptyAceMusicFlashLatentAudio",
                  "CLIPTextEncode", "EmptyLatentAudio", "SaveAudioAdvanced"]


def check_object_info():
    obj = sc._get("/object_info", timeout=60)
    missing = [n for n in REQUIRED_NODES if n not in obj]
    w = {}
    # weight option visibility
    w["M4_base_in_checkpoints"] = "stable_audio_3_medium_base.safetensors" in obj["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    w["M3_ckpt_in_checkpoints"] = "ace_music_v1_flash_int8_convrot.safetensors" in obj["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    w["M1_unet"] = "acestep_v1.5_xl_turbo_bf16.safetensors" in obj["UNETLoader"]["input"]["required"]["unet_name"][0]
    w["M2_unet"] = "minimax_music3_dit_int8_convrot.safetensors" in obj["UNETLoader"]["input"]["required"]["unet_name"][0]
    w["M1_clips"] = all(x in obj["DualCLIPLoader"]["input"]["required"]["clip_name1"][0] for x in ["qwen_0.6b_ace15.safetensors", "qwen_4b_ace15.safetensors"])
    w["M2_clip"] = "minimax_music3_text_encoder_pruned_int8_convrot.safetensors" in obj["CLIPLoader"]["input"]["required"]["clip_name"][0]
    w["M4_clip"] = "t5gemma_b_b_ul2.safetensors" in obj["CLIPLoader"]["input"]["required"]["clip_name"][0]
    w["M1_vae"] = "ace_1.5_vae.safetensors" in obj["VAELoader"]["input"]["required"]["vae_name"][0]
    w["M2_vae"] = "minimax_music3_dav.safetensors" in obj["VAELoader"]["input"]["required"]["vae_name"][0]
    return {"missing_nodes": missing, "weight_options": w, "ok": (not missing and all(w.values()))}


def run_model(mid):
    out_dir = SMOKE_DIR / mid
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = out_dir / "raw.flac"
    reg = {m["id"]: m for m in sc.load_registry()["models"]}
    info = {"model_id": mid, "started": sc.now_iso()}
    p = {"prompt": PROMPT, "lyrics": "", "duration": DURATION, "seed": SEED, "bpm": 78, "keyscale": "C major",
         "language": "en", "filename_prefix": f"music-studio/smoke_{mid}", "overrides": {}}
    if mid == "minimax-music-3":
        p["lyrics"] = "[Instrumental]"
    wf, sent = build_workflow(mid, p)
    sc.save_json(out_dir / "workflow.json", wf)
    t0 = time.time()
    elapsed, cinfo, pid = sc.run_generation(wf, raw, timeout=1800, client_id="music-studio-smoke")
    info["elapsed_s"] = round(elapsed, 2)
    info["prompt_id"] = pid
    info["comfy_output"] = cinfo
    # master
    mres = sc.master_audio(raw, out_dir)
    qa = evaluate_track(raw, out_dir / "master.wav", out_dir / "music_320k.mp3", DURATION)
    params = sent["params"]
    recipe = {
        "theme_id": "smoke",
        "model_id": mid,
        "model_name": reg[mid]["name"],
        "weight_file": [w["rel"].replace("/", "\\") for w in reg[mid]["weights"]],
        "license_snapshot": sc.model_license_snapshot(mid),
        "prompt_master": PROMPT,
        "prompt_sent": sent["prompt_sent"],
        "lyrics": sent.get("lyrics_sent"),
        "seed": SEED,
        "bpm": 78 if mid in ("ace-step-1-5-xl-turbo",) else None,
        "keyscale": "C major" if mid in ("ace-step-1-5-xl-turbo",) else None,
        "duration_requested": DURATION,
        "duration_actual": qa["metrics"]["master"]["duration_actual"],
        "native_sample_rate": qa["metrics"]["raw"]["sample_rate"],
        "steps": params.get("steps"),
        "cfg": params.get("cfg", params.get("encode_cfg_scale")),
        "sampler": params.get("sampler_name", params.get("sampler")),
        "prompt_id": pid,
        "elapsed_s": round(elapsed, 2),
        "lufs": qa["metrics"]["master"]["lufs"],
        "true_peak": qa["metrics"]["master"]["true_peak"],
        "mastering": mres,
        "params_sent": params,
        "qa": qa,
        "release_status": reg[mid]["release_status_default"],
        "created": sc.now_iso(),
    }
    missing = [k for k in REQUIRED_RECIPE if k not in recipe]
    recipe["recipe_required_fields_missing"] = missing
    sc.save_json(out_dir / "recipe.json", recipe)
    ok = qa["status"] == "pass" and not missing
    print(f"[{mid}] {reg[mid]['name']}: elapsed={elapsed:.1f}s dur={qa['metrics']['master']['duration_actual']}s "
          f"sr_raw={qa['metrics']['raw']['sample_rate']} LUFS={qa['metrics']['master']['lufs']} TP={qa['metrics']['master']['true_peak']} "
          f"clipped={qa['metrics']['master']['clipped_samples']} silent={qa['metrics']['master']['silent_ratio']} "
          f"failed={qa['failed_checks']} -> {'PASS' if ok else 'FAIL'}", flush=True)
    return {"model_id": mid, "ok": ok, "elapsed_s": round(elapsed, 2), "qa_status": qa["status"],
            "failed_checks": qa["failed_checks"], "missing_recipe_fields": missing,
            "metrics": qa["metrics"]["master"], "raw_sr": qa["metrics"]["raw"]["sample_rate"]}


def main():
    t0 = time.time()
    alive, stats = sc.comfy_alive()
    if not alive:
        raise SystemExit("ComfyUI 不可达: " + str(stats))
    oi = check_object_info()
    print("object_info ok:", oi["ok"], "missing:", oi["missing_nodes"], "weights:", oi["weight_options"], flush=True)
    results = []
    for mid in ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"]:
        try:
            r = run_model(mid)
        except Exception as e:
            print(f"[{mid}] ERROR {e}", flush=True)
            r = {"model_id": mid, "ok": False, "error": str(e)[:1500]}
        results.append(r)
        sc.save_json(SMOKE_DIR / "smoke_summary.json", {"updated": sc.now_iso(), "object_info": oi, "results": results,
                                                        "total_elapsed_s": round(time.time() - t0, 1)})
    print("SMOKE DONE", "all_ok=", all(r.get("ok") for r in results), "elapsed", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()