# -*- coding: utf-8 -*-
"""batch_summary.py — 汇总第 1 批音频与 MV 状态，输出 batches/<batch>/summary.json 供验收报告使用。"""
from __future__ import annotations

import argparse
from pathlib import Path

from studio_common import STUDIO, load_json, save_json, now_iso


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    a = ap.parse_args()
    batch_dir = STUDIO / "batches" / a.batch
    plan = load_json(batch_dir / "plan.json")
    themes = load_json(STUDIO / "taxonomy" / "themes.json")["themes"]
    by_id = {t["id"]: t for t in themes}
    rows = []
    tot_tracks = 0; pass_tracks = 0; rej_tracks = 0; pending = 0
    elapsed_by_model = {}
    for tid in plan["themes"]:
        t = by_id[tid]
        tdir = STUDIO / "themes" / t["category_slug"] / tid
        theme = load_json(tdir / "theme.json") or {}
        best = load_json(tdir / "review" / "best-pick.json") or {}
        mvqa = load_json(tdir / "mv" / "qa.json") or {}
        models = []
        for mid in t["models"]:
            rec = load_json(tdir / "models" / mid / "recipe.json")
            if not rec:
                models.append({"model_id": mid, "status": "missing"})
                continue
            qa = rec.get("qa", {})
            ok = qa.get("status") == "pass"
            tot_tracks += 1
            pass_tracks += int(ok)
            rej_tracks += int(not ok)
            pending += int(rec.get("release_status") == "pending_review")
            elapsed_by_model.setdefault(mid, []).append(rec.get("elapsed_s") or 0)
            models.append({
                "model_id": mid, "model_name": rec.get("model_name"), "qa": qa.get("status"),
                "lufs": rec.get("lufs"), "true_peak": rec.get("true_peak"),
                "duration_actual": rec.get("duration_actual"), "native_sample_rate": rec.get("native_sample_rate"),
                "elapsed_s": rec.get("elapsed_s"), "release_status": rec.get("release_status"),
                "failed_checks": qa.get("failed_checks", []),
            })
        rows.append({
            "theme_id": tid, "title": theme.get("title"), "category_slug": t["category_slug"],
            "vocal": t["vocal"], "bpm": theme.get("bpm"), "keyscale": theme.get("keyscale"),
            "duration_requested_s": theme.get("duration_requested_s"), "loop": theme.get("loop"),
            "models": models, "best_model": best.get("best_model"), "best_total": best.get("total"),
            "best_release_status": best.get("release_status"),
            "mv": {"status": mvqa.get("status"), "duration_s": (mvqa.get("spec") or {}).get("total_s"),
                   "lufs": (mvqa.get("details") or {}).get("audio_lufs"),
                   "size_mb": mvqa.get("size_mb")},
        })
    out = {
        "batch": a.batch, "generated_at": now_iso(), "themes": len(rows),
        "tracks": tot_tracks, "tracks_pass": pass_tracks, "tracks_failed": rej_tracks,
        "tracks_pending_review": pending,
        "avg_elapsed_by_model": {m: round(sum(v) / len(v), 1) for m, v in elapsed_by_model.items()},
        "sum_elapsed_by_model": {m: round(sum(v), 1) for m, v in elapsed_by_model.items()},
        "rows": rows,
    }
    out["sum_elapsed_s"] = round(sum(out["sum_elapsed_by_model"].values()), 1)
    out["mvs_pass"] = sum(1 for r in rows if r["mv"]["status"] == "pass")
    save_json(batch_dir / "summary.json", out)
    print(f"[summary] themes={out['themes']} tracks={tot_tracks} pass={pass_tracks} fail={rej_tracks} pending_review={pending} "
          f"sum_elapsed={out['sum_elapsed_s']}s mvs_pass={out['mvs_pass']}", flush=True)
    for r in rows:
        print(f"  {r['theme_id']} {r['title']} best={r['best_model']} ({r['best_release_status']}) mv={r['mv']['status']}", flush=True)


if __name__ == "__main__":
    main()