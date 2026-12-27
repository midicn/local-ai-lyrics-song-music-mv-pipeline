# -*- coding: utf-8 -*-
"""Step 06 · Crop/trim every LTX shot to the exact timeline frame count and concat into base_timeline.mp4.

Input : outputs/shots/sXX.mp4 (1920×1088, 24 fps)
Output: outputs/edit/trim/sXX.mp4  (1920×1080, exactly target_frames, video only, libx264 crf 13 fast)
        outputs/edit/base_timeline.mp4  (24 clips stream-copied, 2675 frames = 111.458 s, video only)
        outputs/records/base_timeline.json
Measured on the reference machine: 34.9 s total.

Usage:
    python 06_build_base.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from shots_data import SHOTS, FPS, H, OUT_W, OUT_H, TOTAL_FRAMES

FF = cfg.FFMPEG
SHOT_DIR = str(cfg.SHOTS_DIR)
MID = str(cfg.EDIT_DIR)
TRIM = str(cfg.TRIM_DIR)
REC = str(cfg.REC_DIR)
BASE = str(cfg.EDIT_DIR / "base_timeline.mp4")


def probe_wh(path):
    r = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True)
    txt = r.stderr.decode("utf-8", "replace")
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", txt)
    if not m:
        raise RuntimeError("cannot parse size: " + txt[:500])
    return int(m.group(1)), int(m.group(2))


def count_frames(path):
    r = subprocess.run([FF, "-hide_banner", "-i", path, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True)
    txt = r.stderr.decode("utf-8", "replace")
    ms = re.findall(r"frame=\s*(\d+)", txt)
    if not ms:
        raise RuntimeError("cannot count frames: " + txt[-800:])
    return int(ms[-1])


def main():
    cfg.ensure_dirs()
    t0 = time.time()
    list_path = os.path.join(MID, "concat_list.txt")
    lines = []
    total = 0
    for s in SHOTS:
        sid = s["id"]
        target = s["target_frames"]
        src = os.path.join(SHOT_DIR, sid + ".mp4")
        if not os.path.exists(src) or os.path.getsize(src) < 200000:
            print("MISSING", src, "(run 05_gen_shots.py first)")
            return 1
        w, h = probe_wh(src)
        dst = os.path.join(TRIM, sid + ".mp4")
        vf = []
        if (w, h) != (OUT_W, OUT_H):
            # LTX renders 1920x1088 -> crop 4 px top & bottom to 1920x1080
            assert w == OUT_W and h == H, (sid, w, h)
            vf.append(f"crop={OUT_W}:{OUT_H}:0:{(h - OUT_H) // 2}")
        cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", src]
        if vf:
            cmd += ["-vf", ",".join(vf)]
        cmd += ["-frames:v", str(target), "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "13",
                "-pix_fmt", "yuv420p", "-g", "48", "-movflags", "+faststart", dst]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            print("FFMPEG_FAIL", sid, r.stderr.decode("utf-8", "replace")[-1000:])
            return 1
        n = count_frames(dst)
        ok = "OK" if n == target else "BAD"
        print(f"TRIM {sid} src={w}x{h} -> {OUT_W}x{OUT_H} frames={n}/{target} {ok}", flush=True)
        if n != target:
            print("FRAME_COUNT_MISMATCH", sid, n, target)
            return 1
        total += n
        lines.append("file '" + os.path.abspath(dst).replace("\\", "/").replace("'", "'\\''") + "'")
    if total != TOTAL_FRAMES:
        print("TOTAL_MISMATCH", total, TOTAL_FRAMES)
        return 1
    with open(list_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path,
           "-c", "copy", "-movflags", "+faststart", BASE]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        print("CONCAT_FAIL", r.stderr.decode("utf-8", "replace")[-1500:])
        return 1
    nbase = count_frames(BASE)
    print(f"BASE_DONE frames={nbase}/{TOTAL_FRAMES} bytes={os.path.getsize(BASE)} elapsed={time.time() - t0:.1f}s")
    with open(os.path.join(REC, "base_timeline.json"), "w", encoding="utf-8") as f:
        json.dump({"frames": nbase, "fps": FPS, "size": [OUT_W, OUT_H],
                   "shots": [{"id": s["id"], "target_frames": s["target_frames"]} for s in SHOTS],
                   "elapsed_s": round(time.time() - t0, 1)}, f, ensure_ascii=False, indent=2)
    return 0 if nbase == TOTAL_FRAMES else 1


if __name__ == "__main__":
    sys.exit(main())