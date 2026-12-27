# -*- coding: utf-8 -*-
"""Step 07 · Composite the final MV: base timeline frames + kinetic lyric/title overlay + mastered song.

Pipeline inside this script (single pass, no intermediate frames):
  ffmpeg decodes outputs/edit/base_timeline.mp4 -> rawvideo rgb24 (stdout)
  for each frame i (t = i/24):  layer = overlay_engine.render_overlay(t)
                                out   = alpha_composite(base_rgba, layer)
  raw RGB frames -> ffmpeg stdin:
      -i pipe:0 -i <mastered FLAC>
      -vf "fade=t=in:st=0:d=0.70, fade=t=out:st=111.4583-0.48:d=0.46"
      -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high -level 4.2 -r 24 -g 48 -bf 2
      -c:a aac -b:a 192k -ar 48000 -ac 2 -t 111.4583 -movflags +faststart
Outputs:
  outputs/final/山风跑过的地方_MV_1080p.mp4
  outputs/records/final_render.json, final_ffmpeg.log
Measured on the reference machine: 243.1 s render ≈ 11.0 fps (2675 frames).

Requires: outputs/edit/base_timeline.mp4 (step 06), a mastered song FLAC (step 03 or assets/audio/song01_final.flac),
          ASR word-timestamp JSON (step 02 or records/music/asr_s01_seed20262001.json), and the fonts from config.py.

Usage:
    python 07_composite_final.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from shots_data import FPS, OUT_W, OUT_H, TOTAL_FRAMES

FF = cfg.FFMPEG
BASE = str(cfg.EDIT_DIR / "base_timeline.mp4")
AUDIO = str(cfg.SONG_FLAC)
OUT_DIR = str(cfg.FINAL_DIR)
REC = str(cfg.REC_DIR)
OUT = os.path.join(OUT_DIR, "山风跑过的地方_MV_1080p.mp4")


def main():
    cfg.ensure_dirs()
    for p, hint in ((BASE, "run 06_build_base.py first"),
                    (AUDIO, "run 03_master_song.py first, or keep assets/audio/song01_final.flac in the repo"),
                    (str(cfg.ASR_JSON), "run 02_check_song_asr.py first, or keep records/music/asr_s01_seed20262001.json"),
                    (cfg.SIMKAI, "set SIMKAI_FONT to a KaiTi-compatible TTF/TTC")):
        if not os.path.exists(p):
            raise SystemExit(f"Missing {p}\n  -> {hint}")

    import overlay_engine as oe

    t0 = time.time()
    dur = TOTAL_FRAMES / FPS  # 111.4583
    frame_bytes = OUT_W * OUT_H * 3
    dec_cmd = [FF, "-hide_banner", "-loglevel", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=10 ** 8)
    vf = f"fade=t=in:st=0:d=0.70,fade=t=out:st={dur - 0.48:.3f}:d=0.46"
    enc_cmd = [FF, "-y", "-hide_banner", "-loglevel", "warning",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS), "-i", "pipe:0",
               "-i", AUDIO,
               "-map", "0:v:0", "-map", "1:a:0",
               "-vf", vf,
               "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
               "-r", str(FPS), "-g", "48", "-bf", "2",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
               "-t", f"{dur:.4f}", "-movflags", "+faststart", OUT]
    enc_log = os.path.join(REC, "final_ffmpeg.log")
    enc_logf = open(enc_log, "w", encoding="utf-8")
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE, stdout=enc_logf, stderr=enc_logf, bufsize=10 ** 8)
    t1 = time.time()
    for i in range(TOTAL_FRAMES):
        raw = dec.stdout.read(frame_bytes)
        if len(raw) != frame_bytes:
            print(f"DECODE_SHORT frame {i}: got {len(raw)} bytes", flush=True)
            break
        t = i / FPS
        base = Image.frombuffer("RGB", (OUT_W, OUT_H), raw, "raw", "RGB", 0, 1)
        layer = oe.render_overlay(t)
        out = Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")
        enc.stdin.write(out.tobytes())
        if i % 120 == 0 or i == TOTAL_FRAMES - 1:
            el = time.time() - t1
            sp = (i + 1) / max(el, 1e-6)
            eta = (TOTAL_FRAMES - i - 1) / max(sp, 1e-6)
            print(f"[{i + 1}/{TOTAL_FRAMES}] t={t:.2f}s render {sp:.1f} fps eta {eta:.0f}s", flush=True)
    try:
        enc.stdin.close()
    except Exception as e:
        print("enc stdin close:", e, flush=True)
    enc_rc = enc.wait()
    dec_rc = dec.wait()
    enc_logf.close()
    dec_err = dec.stderr.read().decode("utf-8", "replace")[:800]
    el = time.time() - t1
    print(f"ENCODE_DONE rc={enc_rc} dec_rc={dec_rc} elapsed={el:.1f}s total={time.time() - t0:.1f}s size={os.path.getsize(OUT) if os.path.exists(OUT) else 0}", flush=True)
    if dec_err.strip():
        print("DEC_ERR:", dec_err, flush=True)
    summary = {"output": OUT, "frames": TOTAL_FRAMES, "fps": FPS, "duration": round(dur, 4),
               "size_bytes": os.path.getsize(OUT) if os.path.exists(OUT) else 0,
               "render_seconds": round(el, 1), "encoder_rc": enc_rc, "decoder_rc": dec_rc,
               "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}
    with open(os.path.join(REC, "final_render.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return 0 if enc_rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())