# -*- coding: utf-8 -*-
"""
make_previews.py — 生成站内试听用的 25 秒预览片段（96 kbps / 44.1 kHz / 立体声 MP3）。

输出：music-studio/previews/<tid>/<model-slug>.mp3（≤ 600 KB）
可选：--mv-teasers 为已发布主题生成 15 秒 480p MV 预告片 music-studio/previews/<tid>/mv_teaser_15s.mp4
用法：python make_previews.py [--theme 1-01] [--all] [--force] [--mv-teasers]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

PREVIEW_DIR = sc.STUDIO / "previews"
MAX_PREVIEW_BYTES = 600 * 1024


def ffmpeg(args, timeout=300):
    cmd = [sc.FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout)[:800])
    return r


def make_track_preview(tid, slug, src_mp3: Path, duration_s: float, force=False):
    out = PREVIEW_DIR / tid / f"{slug}.mp3"
    if out.exists() and not force and out.stat().st_size <= MAX_PREVIEW_BYTES:
        return out, out.stat().st_size, "skip"
    out.parent.mkdir(parents=True, exist_ok=True)
    d = float(duration_s or 120.0)
    start = max(0.0, min(max(d * 0.25, 10.0), max(d - 26.0, 0.0)))
    ffmpeg(["-ss", f"{start:.2f}", "-t", "25", "-i", str(src_mp3), "-vn", "-ac", "2", "-ar", "44100",
            "-codec:a", "libmp3lame", "-b:a", "96k", str(out)])
    size = out.stat().st_size
    if size > MAX_PREVIEW_BYTES:
        out.unlink(missing_ok=True)
        raise RuntimeError(f"preview too large: {out} {size} bytes > {MAX_PREVIEW_BYTES}")
    return out, size, "made"


def make_mv_teaser(tid, src_mp4: Path, force=False):
    out = PREVIEW_DIR / tid / "mv_teaser_15s.mp4"
    if out.exists() and not force:
        return out, out.stat().st_size, "skip"
    if not src_mp4.exists():
        return None, 0, "missing"
    out.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg(["-ss", "0", "-t", "15", "-i", str(src_mp4), "-vf", "scale=-2:480,fps=24",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-b:v", "1200k",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)])
    return out, out.stat().st_size, "made"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", default="")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--mv-teasers", action="store_true")
    args = ap.parse_args()

    tax = sc.load_json(sc.STUDIO / "taxonomy" / "themes.json") or {}
    themes = tax.get("themes", [])
    if args.theme:
        themes = [t for t in themes if t["id"] == args.theme]
    made = skipped = total_bytes = 0
    for t in themes:
        tid = t["id"]
        tdir = sc.STUDIO / "themes" / t["category_slug"] / tid
        theme = sc.load_json(tdir / "theme.json")
        if not theme:
            continue
        for raw_slug in theme.get("models", []):
            slug = sc.resolve_model_slug(raw_slug)
            mdir = tdir / "models" / slug
            src = mdir / "music_320k.mp3"
            if not src.exists():
                print(f"[preview] skip {tid} {slug}: mp3 missing", flush=True)
                continue
            rec = sc.load_json(mdir / "recipe.json") or {}
            dur = rec.get("duration_actual") or rec.get("duration_requested") or theme.get("duration_requested_s") or 120.0
            try:
                out, size, status = make_track_preview(tid, slug, src, dur, force=args.force)
                total_bytes += size
                if status == "made":
                    made += 1
                else:
                    skipped += 1
                print(f"[preview] {status} {tid} {slug} {size/1024:.1f} KB", flush=True)
            except Exception as e:
                print(f"[preview] ERROR {tid} {slug}: {e}", flush=True)
        if args.mv_teasers:
            mp4 = tdir / "mv" / "final" / f"{tid}_mv.mp4"
            try:
                out, size, status = make_mv_teaser(tid, mp4, force=args.force)
                if out:
                    print(f"[teaser] {status} {tid} {size/1024/1024:.2f} MB", flush=True)
            except Exception as e:
                print(f"[teaser] ERROR {tid}: {e}", flush=True)
    print(f"[preview] done made={made} skipped={skipped} total={total_bytes/1024/1024:.2f} MB dir={PREVIEW_DIR}", flush=True)


if __name__ == "__main__":
    main()