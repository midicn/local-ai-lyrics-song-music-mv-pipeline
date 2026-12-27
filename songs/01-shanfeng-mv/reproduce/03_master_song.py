# -*- coding: utf-8 -*-
"""Step 03 · Master the selected song 01 (default seed 20262001): pure linear gain to -16 LUFS / TP <= -1.5 dBTP,
export 16-bit 48 kHz stereo FLAC + 320 kbps MP3 with ID3 metadata.

Why linear gain instead of a limiter: the raw YuE2 render is already clean; one constant gain preserves the mix and
avoids pumping. gain = min(-16 - input_i, -1.5 - input_tp).

Outputs:
  outputs/audio/01_山风跑过的地方.flac
  outputs/audio/01_山风跑过的地方.mp3
  outputs/records/mastering.json

Usage:
    python 03_master_song.py
    python 03_master_song.py --src outputs/music/s01_seed20262001.flac
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg


def analyze(path: str):
    p = subprocess.run([cfg.FFMPEG, "-hide_banner", "-i", path, "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    vals = {}
    for k in ("input_i", "input_tp", "input_lra", "input_thresh"):
        m = re.search(r'"' + k + r'"\s*:\s*"([-0-9.]+)"', p.stderr)
        if m:
            vals[k] = float(m.group(1))
    dm = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    if dm:
        vals["duration"] = round(int(dm.group(1)) * 3600 + int(dm.group(2)) * 60 + float(dm.group(3)), 2)
    am = re.search(r"Audio: ([^,]+), (\d+) Hz, ([^,]+), (\w+)", p.stderr)
    if am:
        vals["fmt"] = f"{am.group(1)} {am.group(2)}Hz {am.group(3)} {am.group(4)}"
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(cfg.MUSIC_DIR / f"{cfg.SONG_SLUG}.flac"),
                    help="raw candidate FLAC (default: outputs/music/s01_seed20262001.flac)")
    args = ap.parse_args()
    cfg.ensure_dirs()
    src = args.src
    if not os.path.exists(src):
        raise SystemExit("Missing raw FLAC %s — run 01_gen_song_yue2.py first, or pass --src <file.flac>." % src)

    before = analyze(src)
    gain = round(min(-16.0 - before["input_i"], -1.5 - before["input_tp"]), 2)
    base = "01_山风跑过的地方"
    flac = str(cfg.AUDIO_DIR / (base + ".flac"))
    mp3 = str(cfg.AUDIO_DIR / (base + ".mp3"))
    meta = ["-metadata", "title=山风跑过的地方", "-metadata", "artist=AI 生成 · YuE2-3B",
            "-metadata", "album=山野民谣 · 五首", "-metadata", "track=01"]
    subprocess.run([cfg.FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
                    "-af", f"volume={gain}dB", "-c:a", "flac", "-compression_level", "8",
                    "-sample_fmt", "s16", "-ar", "48000", "-ac", "2"] + meta + [flac], check=True)
    after = analyze(flac)
    subprocess.run([cfg.FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", flac,
                    "-c:a", "libmp3lame", "-b:a", "320k", "-ar", "48000", "-ac", "2",
                    "-id3v2_version", "3"] + meta + [mp3], check=True)
    rec = {"idx": "01", "title": "山风跑过的地方", "source_flac": src, "flac": flac, "mp3": mp3,
           "gain_db": gain, "before": before, "after": after,
           "flac_mb": round(os.path.getsize(flac) / 1e6, 2), "mp3_mb": round(os.path.getsize(mp3) / 1e6, 2)}
    (cfg.REC_DIR / "mastering.json").write_text(json.dumps([rec], ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rec, ensure_ascii=False, indent=2))
    print("\nMASTER_DONE", flac)
    print("next: 04_gen_keyframes.py (uses the mastered FLAC later at step 07)")


if __name__ == "__main__":
    main()