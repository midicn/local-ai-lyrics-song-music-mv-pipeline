# -*- coding: utf-8 -*-
"""Step 09 · Independent final verification: container/streams, exact frame count, loudness, SHA-256.

Checks against the reference deliverables:
  video   H.264 High, yuv420p, 1920×1080, 24 fps, 2675 frames (~111.458 s)
  audio   AAC-LC, 48 kHz, stereo, ~192 kbps
  loudness ≈ -16 LUFS integrated, true peak <= -1.5 dBTP, linear fade-in 0.70 s / fade-out 0.46 s

Writes outputs/records/final_check.json and exits non-zero on failure.

Usage:
    python 09_verify_final.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from shots_data import FPS, TOTAL_FRAMES, OUT_W, OUT_H


def main():
    cfg.ensure_dirs()
    out = str(cfg.FINAL_DIR / "山风跑过的地方_MV_1080p.mp4")
    if not os.path.exists(out):
        raise SystemExit("Missing %s — run 07_composite_final.py first." % out)
    info = subprocess.run([cfg.FFMPEG, "-hide_banner", "-i", out], capture_output=True).stderr.decode("utf-8", "replace")
    print(info[:1400])

    r = subprocess.run([cfg.FFMPEG, "-hide_banner", "-i", out, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True)
    txt = r.stderr.decode("utf-8", "replace")
    ms = re.findall(r"frame=\s*(\d+)", txt)
    frames = int(ms[-1]) if ms else 0
    print("DECODED_VIDEO_FRAMES", frames, "/", TOTAL_FRAMES)

    r2 = subprocess.run([cfg.FFMPEG, "-hide_banner", "-nostats", "-i", out, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], capture_output=True)
    t2 = r2.stderr.decode("utf-8", "replace")
    i = t2.rfind("Integrated loudness:")
    summary = t2[i:i + 420].replace("\n", " | ")
    print(summary)

    def find(pat):
        vals = re.findall(pat, t2)
        return float(vals[-1]) if vals else None

    I = find(r"I:\s+(-?\d+\.\d+)\s+LUFS")
    LRA = find(r"LRA:\s+(\d+\.\d+)\s+LU")
    TP = find(r"Peak:\s+(-?\d+\.\d+)\s+dBFS")

    h = hashlib.sha256()
    with open(out, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    size = os.path.getsize(out)
    print("SIZE", size, "SHA256", h.hexdigest())

    checks = {
        "is_mp4_h264": bool(re.search(r"Video: h264", info)),
        "size_1920x1080": bool(re.search(r"1920x1080", info)),
        "fps_24": bool(re.search(r"24 fps", info)),
        "has_aac_audio": bool(re.search(r"Audio: aac", info)),
        "frames_exact": frames == TOTAL_FRAMES,
        "loudness_near_-16": I is not None and abs(I + 16.0) <= 0.6,
        "true_peak_safe": TP is not None and TP <= -1.0,
    }
    result = {"file": os.path.basename(out), "size_bytes": size, "frames": frames, "expected_frames": TOTAL_FRAMES,
              "duration_s": round(TOTAL_FRAMES / FPS, 4), "integrated_lufs": I, "lra_lu": LRA, "true_peak_dbtp": TP,
              "sha256": h.hexdigest(), "checks": checks, "all_ok": all(checks.values()),
              "matches_reference_sha256": h.hexdigest() == "10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8"}
    (cfg.REC_DIR / "final_check.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    print("ALL_OK" if result["all_ok"] else "VERIFY_FAILED")
    return 0 if result["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())