# -*- coding: utf-8 -*-
"""Step 02 · QA the YuE2 candidates with local ASR (faster-whisper small, CPU int8).

For every outputs/music/s01_seed*.flac this script:
  1. transcribes with word timestamps (language=zh, beam_size=5),
  2. compares each of the 18 written lyric lines against the full transcript by
     character-level LCS ratio (punctuation stripped), reporting per-line ratio,
     average ratio, coverage (fraction of lines >= 0.6), first/last sung word time,
  3. measures loudness / true peak via ffmpeg loudnorm analysis,
  4. saves outputs/records/asr_s01_seed<seed>.json  (word timestamps are later
     reused by overlay_engine.py to drive the per-character karaoke timing),
  5. merges everything into outputs/records/asr_summary.json.

Usage:
    python 02_check_song_asr.py
    python 02_check_song_asr.py 20262001          # only one candidate
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg


def parse_lines(lyrics: str):
    return [ln.strip() for ln in lyrics.splitlines() if ln.strip() and not ln.strip().startswith("[")]


def norm(t: str) -> str:
    return re.sub(r"[^\u4e00-\u9fff]", "", t)


def lcs_ratio(target: str, full: str):
    m, n = len(target), len(full)
    if m == 0:
        return 0.0, 0
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        ti = target[i]
        row = dp[i]
        nxt = dp[i + 1]
        for j in range(n):
            if ti == full[j]:
                nxt[j + 1] = row[j] + 1
            else:
                nxt[j + 1] = row[j + 1] if row[j + 1] >= nxt[j] else nxt[j]
    return round(dp[m][n] / m, 3), dp[m][n]


def asr(path: str):
    # faster-whisper can either be installed in the active venv (pip install faster-whisper)
    # or live in a standalone package dir such as <COMFYUI_DIR>/_tools/_asr_pkgs (override: ASR_PKGS).
    extra_pkgs = os.environ.get("ASR_PKGS") or str(cfg.COMFYUI_DIR / "_tools" / "_asr_pkgs")
    if os.path.isdir(extra_pkgs) and extra_pkgs not in sys.path:
        sys.path.insert(0, extra_pkgs)
    from faster_whisper import WhisperModel
    import numpy as np

    os.makedirs(cfg.ASR_MODEL_ROOT, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8", download_root=str(cfg.ASR_MODEL_ROOT))
    wav = path + ".16k.wav"
    subprocess.run([cfg.FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", path,
                    "-ac", "1", "-ar", "16000", "-f", "wav", wav], check=True)
    with wave.open(wav, "rb") as w:
        raw = w.readframes(w.getnframes())
    os.remove(wav)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, info = model.transcribe(audio, language="zh", vad_filter=False, beam_size=5, word_timestamps=True)
    out = []
    for s in segs:
        words = [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(), "words": words})
    return {"duration": round(info.duration, 2), "segments": out}


def audio_metrics(path: str):
    p = subprocess.run([cfg.FFMPEG, "-hide_banner", "-i", path, "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    vals = {}
    for k in ("input_i", "input_tp", "input_lra"):
        m = re.search(r'"' + k + r'"\s*:\s*"([-0-9.]+)"', p.stderr)
        if m:
            vals[k] = float(m.group(1))
    dm = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    if dm:
        vals["file_sec"] = round(int(dm.group(1)) * 3600 + int(dm.group(2)) * 60 + float(dm.group(3)), 2)
    return vals


def main():
    cfg.ensure_dirs()
    song = json.loads((cfg.DATA_DIR / "song01.json").read_text(encoding="utf-8"))
    lines = parse_lines(song["lyrics_block"])
    args = [a for a in sys.argv[1:] if a.isdigit()]
    files = sorted(glob.glob(str(cfg.MUSIC_DIR / "s01_seed*.flac")))
    if args:
        files = [f for f in files if any(a in os.path.basename(f) for a in args)]
    if not files:
        raise SystemExit("No candidates found in %s — run 01_gen_song_yue2.py first." % cfg.MUSIC_DIR)

    summary = []
    for path in files:
        base = os.path.splitext(os.path.basename(path))[0]
        m = re.match(r"(s\d+)_seed(\d+)", base)
        sid, seed = m.group(1), int(m.group(2))
        print("=" * 20, base, flush=True)
        r = asr(path)
        full = "".join(s["text"] for s in r["segments"])
        hits = []
        for ln in lines:
            ratio, lcs = lcs_ratio(norm(ln), norm(full))
            hits.append({"line": ln, "ratio": ratio, "lcs": lcs, "len": len(norm(ln))})
        cov = round(sum(1 for h in hits if h["ratio"] >= 0.6) / len(hits), 3)
        avg = round(sum(h["ratio"] for h in hits) / len(hits), 3)
        met = audio_metrics(path)
        words = [w for s in r["segments"] for w in s["words"]]
        first_w = words[0]["s"] if words else None
        last_w = words[-1]["e"] if words else None
        out = {"song_id": sid, "title": song["title"], "seed": seed, "candidate_file": os.path.basename(path),
               "duration": r["duration"], "audio": met, "full_text": full, "segments": r["segments"],
               "line_hits": hits, "avg_ratio": avg, "coverage_0.6": cov, "first_word": first_w, "last_word": last_w}
        (cfg.REC_DIR / f"asr_{base}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print("DUR", r["duration"], "AVG", avg, "COV", cov, "WORDS", first_w, "->", last_w,
              "LUFS", met.get("input_i"), "TP", met.get("input_tp"), flush=True)
        print(full, flush=True)
        for h in hits:
            print("  ", h["ratio"], h["line"], flush=True)
        summary.append({"base": base, "song_id": sid, "seed": seed, "duration": r["duration"],
                        "file_sec": met.get("file_sec"), "avg_ratio": avg, "coverage": cov,
                        "line_ratios": [h["ratio"] for h in hits], "first_word": first_w, "last_word": last_w,
                        "lufs": met.get("input_i"), "tp": met.get("input_tp")})

    sp = cfg.REC_DIR / "asr_summary.json"
    old = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else []
    d = {x["base"]: x for x in old}
    for x in summary:
        d[x["base"]] = x
    sp.write_text(json.dumps([d[k] for k in sorted(d)], ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nSUMMARY (pick: high coverage, early first word, healthy tail, no clipping)")
    for x in sorted(summary, key=lambda z: z["base"]):
        print(f"  {x['base']}  dur={x['duration']:>6.2f}s  avg={x['avg_ratio']:.3f}  cov={x['coverage']:.3f}  "
              f"vocal={x['first_word']}→{x['last_word']}  LUFS={x['lufs']}  TP={x['tp']}")
        print(f"      line ratios: {x['line_ratios']}")


if __name__ == "__main__":
    main()