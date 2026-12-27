# -*- coding: utf-8 -*-
"""Step 08 · Extract QA frames from the final MV and build cover / preview sheets / storyboard / verify JSON.

Reads : outputs/final/山风跑过的地方_MV_1080p.mp4, outputs/keyframes/sXX.png
Writes: outputs/final/封面_山风跑过的地方.jpg  (title frame at 4.8 s)
        outputs/final/成片预览_字幕节点.jpg    (20 frames, 4×5 contact sheet)
        outputs/final/分镜总览_24镜.jpg        (24 keyframes with time ranges + lyric lines)
        outputs/final/字幕样式预览_6帧.jpg     (title / verse / chorus / verse2 / outro / end-card)
        outputs/qa/final_t*.jpg                (20 full-res QA frames)
        outputs/records/final_verify.json      (size, frames, LUFS, LRA, true peak, sha256)

Usage:
    python 08_make_deliverables.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from shots_data import SHOTS, LYRICS, FPS, TOTAL_FRAMES, OUT_W, OUT_H

FF = cfg.FFMPEG
OUTDIR = str(cfg.FINAL_DIR)
REC = str(cfg.REC_DIR)
FINAL = str(cfg.FINAL_DIR / "山风跑过的地方_MV_1080p.mp4")
KFDIR = str(cfg.KF_DIR)
QUAL = str(cfg.QA_DIR)
FONT_B = cfg.MSYHB
FONT_R = cfg.MSYH


def grab(t, w=OUT_W, h=OUT_H):
    raw = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", FINAL, "-frames:v", "1",
                          "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    assert len(raw) == w * h * 3, (t, len(raw))
    return Image.frombytes("RGB", (w, h), raw)


def shot_ranges():
    out = []
    acc = 0
    for s in SHOTS:
        st = acc / FPS
        acc += s["target_frames"]
        en = acc / FPS
        out.append((s["id"], st, en, s["scene"]))
    return out, acc / FPS


RANGES, TOTAL_DUR = shot_ranges()


def lyrics_in(t0, t1):
    res = []
    for L in LYRICS:
        ov = min(t1, L["end"]) - max(t0, L["start"])
        if ov > 0.4:
            res.append(L["id"] + " " + L["main"] + " " + L["accent"])
    return " / ".join(res)


def main():
    cfg.ensure_dirs()
    if not os.path.exists(FINAL):
        raise SystemExit("Missing final video %s — run 07_composite_final.py first." % FINAL)
    for p in (FONT_B, FONT_R):
        if not os.path.exists(p):
            raise SystemExit("Missing font %s — set MSYH_FONT / MSYHBD_FONT." % p)

    # 1) QA full-res frames
    qa_times = [4.8, 12.04, 16.66, 21.32, 25.80, 31.28, 35.94, 40.54, 44.00, 58.26, 62.90, 67.52, 72.06, 77.44, 82.08, 86.72, 90.14, 105.20, 109.04, 110.9]
    for t in qa_times:
        grab(t).save(os.path.join(QUAL, f"final_t{t:06.2f}.jpg"), quality=93)

    # 2) cover from final title frame
    grab(4.8).save(os.path.join(OUTDIR, "封面_山风跑过的地方.jpg"), quality=94)

    # 3) preview sheet from final frames (4 x 5)
    labels = {
        4.8: "片头 · 片名", 12.04: "L01", 16.66: "L02", 21.32: "L03", 25.80: "L04", 31.28: "L05 · 副歌", 35.94: "L06",
        40.54: "L07", 44.00: "L08", 58.26: "L09", 62.90: "L10", 67.52: "L11", 72.06: "L12", 77.44: "L13 · 副歌", 82.08: "L14",
        86.72: "L15", 90.14: "L16", 105.20: "L17", 109.04: "L18", 110.9: "片尾 · 完",
    }
    cols, cw, ch, bar = 4, 480, 270, 34
    rows = (len(qa_times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * (ch + bar)), (14, 16, 14))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_B, 21)
    fs = ImageFont.truetype(FONT_R, 16)
    for k, t in enumerate(qa_times):
        x = (k % cols) * cw
        y = (k // cols) * (ch + bar)
        im = grab(t, cw, ch)
        sheet.paste(im, (x, y))
        sid = next(s for s, a, b, _ in RANGES if a <= t < b)
        L = next((L for L in LYRICS if L["start"] - 0.1 <= t <= L["end"] + 0.1), None)
        sub = (L["main"] + " " + L["accent"]) if L else ("片头" if t < 8.9 else ("片尾" if t > 109.8 else "—"))
        d.text((x + 8, y + ch + 5), f"{labels.get(t, '')}   {t:05.1f}s  {sid}", font=f, fill=(255, 226, 150))
        tw = d.textlength(sub, font=fs)
        if tw < cw - 190:
            d.text((x + cw - tw - 8, y + ch + 8), sub, font=fs, fill=(243, 240, 228))
    sheet.save(os.path.join(OUTDIR, "成片预览_字幕节点.jpg"), quality=90)

    # 4) storyboard sheet from Qwen keyframes (4 x 6)
    cols, cw, ch, bar = 4, 480, 272, 62
    rows = 6
    sheet = Image.new("RGB", (cols * cw, rows * (ch + bar)), (13, 15, 13))
    d = ImageDraw.Draw(sheet)
    f1 = ImageFont.truetype(FONT_B, 20)
    f2 = ImageFont.truetype(FONT_R, 15)
    for k, (sid, t0, t1, _) in enumerate(RANGES):
        x = (k % cols) * cw
        y = (k // cols) * (ch + bar)
        im = Image.open(os.path.join(KFDIR, sid + ".png")).convert("RGB").resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d.text((x + 8, y + ch + 3), f"{sid}   {t0:05.1f}–{t1:05.1f}s", font=f1, fill=(255, 228, 150))
        ly = lyrics_in(t0, t1) or ("片头 · 片名" if sid == "s01" else ("片尾 · 完" if sid == "s24" else "纯风景 / 器乐间奏"))
        if len(ly) > 34:
            cut = ly.rfind(" ", 0, 34)
            if cut < 10:
                cut = 34
            d.text((x + 8, y + ch + 30), ly[:cut], font=f2, fill=(242, 240, 230))
            d.text((x + 8, y + ch + 47), ly[cut:].strip(), font=f2, fill=(242, 240, 230))
        else:
            d.text((x + 8, y + ch + 32), ly, font=f2, fill=(242, 240, 230))
    sheet.save(os.path.join(OUTDIR, "分镜总览_24镜.jpg"), quality=90)

    # 5) subtitle style close-up sheet (6 full-res frames)
    st_times = [("片头", 4.8), ("L01 主歌", 12.04), ("L05 副歌", 31.28), ("L09 主歌", 58.26), ("L17 尾段", 105.20), ("片尾", 110.9)]
    cw2, ch2 = 960, 540
    sheet = Image.new("RGB", (cw2 * 2, ch2 * 3), (10, 10, 10))
    for k, (nm, t) in enumerate(st_times):
        x = (k % 2) * cw2
        y = (k // 2) * ch2
        sheet.paste(grab(t, cw2, ch2), (x, y))
    sheet.save(os.path.join(OUTDIR, "字幕样式预览_6帧.jpg"), quality=92)

    # 6) verify JSON
    info = subprocess.run([FF, "-hide_banner", "-i", FINAL], capture_output=True).stderr.decode("utf-8", "replace")
    r = subprocess.run([FF, "-hide_banner", "-i", FINAL, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True)
    ms = re.findall(r"frame=\s*(\d+)", r.stderr.decode("utf-8", "replace"))
    nframes = int(ms[-1])
    r2 = subprocess.run([FF, "-hide_banner", "-nostats", "-i", FINAL, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], capture_output=True)
    t2 = r2.stderr.decode("utf-8", "replace")

    def find(pat):
        vals = re.findall(pat, t2)
        return float(vals[-1]) if vals else None

    I = find(r"I:\s+(-?\d+\.\d+)\s+LUFS")
    LRA = find(r"LRA:\s+(\d+\.\d+)\s+LU")
    TP = find(r"Peak:\s+(-?\d+\.\d+)\s+dBFS")
    h = hashlib.sha256()
    with open(FINAL, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    verify = dict(file=os.path.basename(FINAL), size_bytes=os.path.getsize(FINAL), duration_s=round(TOTAL_FRAMES / FPS, 4),
                  frames=nframes, fps=FPS, width=OUT_W, height=OUT_H, video="H.264 High yuv420p",
                  audio="AAC-LC 48 kHz stereo 192 kbps", integrated_lufs=I, lra_lu=LRA, true_peak_dbtp=TP,
                  sha256=h.hexdigest(), ffmpeg_probe=info.strip().splitlines()[0:12])
    with open(os.path.join(REC, "final_verify.json"), "w", encoding="utf-8") as fh:
        json.dump(verify, fh, ensure_ascii=False, indent=2)
    print("DONE", json.dumps({k: verify[k] for k in ("size_bytes", "frames", "integrated_lufs", "true_peak_dbtp", "sha256")}, ensure_ascii=False))


if __name__ == "__main__":
    main()