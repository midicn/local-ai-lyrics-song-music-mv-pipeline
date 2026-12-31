# -*- coding: utf-8 -*-
"""
run_theme.py — S2 多模型生成 + S3 母带 + S4 客观 QA（单主题）。
用法:
  python run_theme.py --theme 1-01 [--models ace-step-1-5-xl-turbo,minimax-music-3] [--force] [--free-after]
输出: themes/<大类>/<主题ID>/models/<model-slug>/raw.flac, master.wav, music_320k.mp3, recipe.json, workflow.json
"""
import argparse
import re
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc
from workflows import build_workflow
from qa_audio import evaluate_track

SLUG_ACE_STEP = "ace-step-1-5-xl-turbo"
SLUG_MINIMAX = "minimax-music-3"


def find_theme_dir(tid):
    tax = sc.load_json(sc.STUDIO / "taxonomy" / "themes.json")
    for t in tax["themes"]:
        if t["id"] == tid:
            return sc.STUDIO / "themes" / t["category_slug"] / tid
    raise SystemExit("unknown theme " + tid)


def clean_lyrics(text):
    lines = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("(") and s.endswith(")"):
            continue
        lines.append(ln.rstrip())
    return "\n".join(lines).strip() + "\n"


def run_one(theme, root, mid, force=False, free_after=False):
    slug = sc.resolve_model_slug(mid)
    reg = {m["id"]: m for m in sc.load_registry()["models"]}
    out = root / "models" / slug
    out.mkdir(parents=True, exist_ok=True)
    recipe_p = out / "recipe.json"
    raw = out / "raw.flac"
    if not force and recipe_p.exists() and (out / "master.wav").exists() and (out / "music_320k.mp3").exists():
        old = sc.load_json(recipe_p)
        if old.get("qa", {}).get("status") == "pass":
            print(f"  [{theme['theme_id']}][{slug}] exists & pass, skip", flush=True)
            return old
    vocal = theme["vocal"]
    prompt = (root / "prompts" / f"{slug}.txt").read_text(encoding="utf-8").strip()
    lyrics_clean = ""
    if vocal:
        lyrics_clean = clean_lyrics((root / theme["lyrics_file"]).read_text(encoding="utf-8"))
    if slug == SLUG_MINIMAX:
        lyrics_sent = lyrics_clean if vocal else "[Instrumental]"
    else:
        lyrics_sent = lyrics_clean if vocal else ""
    language = theme["language"] if vocal else "en"
    batch = int(theme.get("batch") or 1)
    p = {
        "prompt": prompt, "lyrics": lyrics_sent, "duration": float(theme["duration_requested_s"]),
        "seed": int(theme["seed"]), "bpm": int(theme["bpm"]), "keyscale": theme["keyscale"], "language": language,
        "filename_prefix": f"music-studio/batch-{batch:02d}/{theme['theme_id']}_{slug}",
        "overrides": (theme.get("model_overrides") or {}).get(slug, {}) or (theme.get("model_overrides") or {}).get(mid, {}),
    }
    wf, sent = build_workflow(slug, p)
    sc.save_json(out / "workflow.json", wf)
    t0 = time.time()
    print(f"  [{theme['theme_id']}][{slug}] submit dur={p['duration']}s seed={p['seed']} ...", flush=True)
    try:
        elapsed, cinfo, pid = sc.run_generation(wf, raw, timeout=2400, client_id="music-studio", free_before=True, free_after=free_after)
    except Exception as e:
        print(f"  [{theme['theme_id']}][{slug}] GEN FAIL: {e}", flush=True)
        sc.save_json(out / "error.json", {"time": sc.now_iso(), "error": str(e)[:3000], "prompt": prompt, "params": sent["params"]})
        raise
    mres = sc.master_audio(raw, out)
    qa = evaluate_track(raw, out / "master.wav", out / "music_320k.mp3", p["duration"])
    params = sent["params"]
    recipe = {
        "theme_id": theme["theme_id"], "model_id": slug, "model_slug": slug, "model_name": reg[slug]["name"],
        "weight_file": [w["rel"].replace("/", "\\") for w in reg[slug]["weights"]],
        "license_snapshot": sc.model_license_snapshot(slug),
        "prompt_master": theme["prompt_master"], "prompt_sent": sent["prompt_sent"], "lyrics": sent.get("lyrics_sent"),
        "seed": p["seed"], "bpm": p["bpm"] if slug == SLUG_ACE_STEP else None,
        "keyscale": p["keyscale"] if slug == SLUG_ACE_STEP else None,
        "duration_requested": p["duration"], "duration_actual": qa["metrics"]["master"]["duration_actual"],
        "native_sample_rate": qa["metrics"]["raw"]["sample_rate"],
        "steps": params.get("steps"), "cfg": params.get("encode_cfg_scale", params.get("cfg")) or "n/a",
        "sampler": params.get("sampler_name", params.get("sampler")),
        "prompt_id": pid, "elapsed_s": round(elapsed, 2),
        "lufs": qa["metrics"]["master"]["lufs"], "true_peak": qa["metrics"]["master"]["true_peak"],
        "mastering": mres, "params_sent": params, "qa": qa,
        "release_status": reg[slug]["release_status_default"], "ai_generated": True, "created": sc.now_iso(),
    }
    sc.save_json(recipe_p, recipe)
    st = "PASS" if qa["status"] == "pass" else "FAIL"
    print(f"  [{theme['theme_id']}][{slug}] done {elapsed:.0f}s dur={recipe['duration_actual']}s raw_sr={recipe['native_sample_rate']} "
          f"LUFS={recipe['lufs']} TP={recipe['true_peak']} -> {st} {qa['failed_checks'] or ''}", flush=True)
    return recipe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--models", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--free-after", action="store_true")
    args = ap.parse_args()
    root = find_theme_dir(args.theme)
    theme = sc.load_json(root / "theme.json")
    if args.models.strip():
        models = [sc.resolve_model_slug(m.strip()) for m in args.models.split(",") if m.strip()]
    else:
        models = [sc.resolve_model_slug(m) for m in theme["models"]]
    print(f"THEME {args.theme} {theme['title']} models={models} dur={theme['duration_requested_s']}s", flush=True)
    results = []
    for mid in models:
        if mid not in theme["models"]:
            print(f"  skip {mid}: not in theme models {theme['models']}", flush=True)
            continue
        try:
            r = run_one(theme, root, mid, force=args.force, free_after=args.free_after)
            results.append({"model": mid, "ok": r["qa"]["status"] == "pass", "failed": r["qa"]["failed_checks"]})
        except Exception as e:
            traceback.print_exc()
            results.append({"model": mid, "ok": False, "error": str(e)[:800]})
    sc.save_json(root / "run_state.json", {"theme_id": args.theme, "updated": sc.now_iso(), "results": results})
    print("THEME DONE", args.theme, "ok=", all(x["ok"] for x in results), results, flush=True)


if __name__ == "__main__":
    main()