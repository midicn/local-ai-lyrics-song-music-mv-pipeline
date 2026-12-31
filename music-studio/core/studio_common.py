# -*- coding: utf-8 -*-
"""
studio_common.py — music-studio 公共工具：路径、ComfyUI 客户端、ffmpeg 测量与音频分析。
全部本地执行，不访问网络。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

# make stdout UTF-8 on Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

STUDIO = Path(__file__).resolve().parent.parent
PROJECT = STUDIO.parent
MODELS_JSON = STUDIO / "models" / "model-registry.json"
MODEL_ID_MAP_JSON = STUDIO / "models" / "model-id-map.json"
COMFY_ROOT = Path(r"C:\comfyui")
COMFY_OUT = COMFY_ROOT / "output"
FFMPEG = r"C:\comfyui\venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
HOST = "http://127.0.0.1:8188"
PYTHON = sys.executable

TARGET_LUFS = -16.0
MAX_TRUE_PEAK = -1.0
TARGET_SR = 48000


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S+08:00", time.localtime())


def load_json(p, default=None):
    p = Path(p)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def load_registry():
    return load_json(MODELS_JSON)


def load_model_id_map():
    """历史代号 → {slug, name, ...}；仅用于兼容旧参数与迁移，不写入新数据。"""
    raw = load_json(MODEL_ID_MAP_JSON) or {}
    return raw.get("mappings", {})


def resolve_model_slug(value):
    """把旧代号、显示名或 slug 统一解析为稳定 slug。"""
    if value is None:
        return value
    key = str(value).strip()
    if not key:
        return key
    reg = load_registry() or {}
    for m in reg.get("models", []):
        if key == m.get("id") or key.lower() == m.get("id", "").lower():
            return m["id"]
        if key == m.get("name") or key.lower() == m.get("name", "").lower():
            return m["id"]
    for alias, info in load_model_id_map().items():
        if key == alias or key.lower() == alias.lower() or key == info.get("slug") or key.lower() == info.get("slug", "").lower():
            return info["slug"]
    raise KeyError(value)


def model_display_name(model_id):
    reg = load_registry() or {}
    for m in reg.get("models", []):
        if m.get("id") == model_id:
            return m.get("name", model_id)
    return model_id


def model_license_snapshot(model_id):
    model_id = resolve_model_slug(model_id)
    reg = load_registry()
    for m in reg["models"]:
        if m["id"] == model_id:
            l = m["license"]
            return {"model_id": model_id, "model_name": m["name"], "license": l["name"], "short": l["short"],
                    "commercial_use": l["commercial_use"], "revenue_threshold": l["revenue_threshold"],
                    "attribution": l["attribution"], "source_url": l["source_url"]}
    raise KeyError(model_id)


# ----------------------------------------------------------------------------- ComfyUI
def _get(path, timeout=60):
    req = urllib.request.Request(HOST + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _post(path, data=None, timeout=180):
    body = json.dumps(data or {}).encode("utf-8")
    req = urllib.request.Request(HOST + path, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def comfy_alive():
    try:
        s = _get("/system_stats", timeout=5)
        return True, s
    except Exception as e:
        return False, str(e)


def comfy_free(wait=2.0):
    try:
        _post("/free", {"unload_models": True, "free_memory": True})
    except Exception as e:
        print("  [warn] /free failed:", e, flush=True)
    time.sleep(wait)


def comfy_submit(wf, client_id="music-studio"):
    res = json.loads(_post("/prompt", {"prompt": wf, "client_id": client_id}))
    if res.get("node_errors"):
        raise RuntimeError("node_errors: " + json.dumps(res["node_errors"], ensure_ascii=False)[:3000])
    if "prompt_id" not in res:
        raise RuntimeError("no prompt_id in: " + json.dumps(res, ensure_ascii=False)[:1500])
    return res["prompt_id"]


def comfy_wait(prompt_id, timeout=2400, poll=3.0, log=print):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(poll)
        h = _get(f"/history/{prompt_id}")
        if prompt_id in h:
            e = h[prompt_id]
            st = e.get("status", {})
            if st.get("status_str") not in ("success",):
                raise RuntimeError("status: " + json.dumps(st, ensure_ascii=False)[:2500])
            return e, time.time() - t0
    raise TimeoutError(f"comfy timeout after {timeout}s prompt_id={prompt_id}")


def comfy_output_audio(entry):
    outs = entry.get("outputs", {})
    for node_id, node_out in outs.items():
        for item in node_out.get("audio", []) + node_out.get("images", []):
            fn = item.get("filename") or item.get("file")
            if fn:
                p = COMFY_OUT / item.get("subfolder", "") / fn
                return p, {"node_id": node_id, **item}
    raise RuntimeError("no audio output: " + json.dumps(outs, ensure_ascii=False)[:800])


def run_generation(wf, out_flac, timeout=2400, client_id="music-studio", free_before=True, free_after=False):
    """提交工作流并等待，将输出复制为 out_flac。返回 (elapsed_s, comfy_output_info, prompt_id)"""
    if free_before:
        comfy_free()
    pid = comfy_submit(wf, client_id=client_id)
    entry, elapsed = comfy_wait(pid, timeout=timeout)
    src, info = comfy_output_audio(entry)
    if not src.exists():
        raise RuntimeError(f"comfy output missing: {src}")
    out_flac = Path(out_flac)
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, out_flac)
    if free_after:
        comfy_free()
    return elapsed, info, pid


# ----------------------------------------------------------------------------- ffmpeg helpers
def ffmpeg_run(args, timeout=600):
    cmd = [FFMPEG, "-hide_banner", "-nostats", "-y"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def measure_loudness(path):
    """EBU R128 integrated loudness (LUFS), loudness range, true peak (dBTP) via ffmpeg ebur128."""
    rc, out, err = ffmpeg_run(["-i", str(path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
    txt = err
    # last Summary block
    idx = txt.rfind("Summary:")
    blk = txt[idx:] if idx >= 0 else txt

    def grab(pat, s=blk):
        m = re.search(pat, s)
        return float(m.group(1)) if m else None
    I = grab(r"I:\s+(-?[\d.]+)\s+LUFS")
    LRA = grab(r"LRA:\s+(-?[\d.]+)\s+LU")
    TP = grab(r"Peak:\s+(-?[\d.]+)\s+dBFS")
    return {"lufs": I, "lra": LRA, "true_peak": TP}


def decode_pcm(path, sr=TARGET_SR, channels=2):
    """decode to float32 numpy array shape (n, channels)."""
    import numpy as np
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(path), "-ac", str(channels), "-ar", str(sr),
           "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("decode failed: " + r.stderr.decode("utf-8", "replace")[:500])
    a = np.frombuffer(r.stdout, dtype=np.float32)
    a = a[: len(a) // channels * channels].reshape(-1, channels)
    return a


def analyze_pcm(path, sr=TARGET_SR, channels=2, clip_thresh=0.999, silence_db=-50.0, win_s=0.4):
    """objective metrics: duration, sample peak, clipping, rms, silence ratio, DC offset."""
    import numpy as np
    a = decode_pcm(path, sr=sr, channels=channels)
    n = a.shape[0]
    dur = n / sr
    peak = float(np.max(np.abs(a))) if n else 0.0
    peak_db = 20 * np.log10(max(peak, 1e-9))
    clipped = int(np.sum(np.abs(a) >= clip_thresh))
    rms = float(np.sqrt(np.mean(a.astype(np.float64) ** 2))) if n else 0.0
    rms_db = 20 * np.log10(max(rms, 1e-9))
    win = int(win_s * sr)
    if n >= win:
        m = n // win
        frames = a[: m * win].reshape(m, win, channels).astype(np.float64)
        frms = np.sqrt(np.mean(frames ** 2, axis=(1, 2)))
        fdb = 20 * np.log10(np.maximum(frms, 1e-9))
        silent_ratio = float(np.mean(fdb < silence_db))
        first_audible = float(np.argmax(fdb >= silence_db) * win_s)
        # tail: seconds from last audible window to end
        rev = np.argmax(fdb[::-1] >= silence_db)
        tail_silence = float(rev * win_s)
    else:
        silent_ratio, first_audible, tail_silence = 0.0, 0.0, 0.0
    dc = [float(x) for x in np.mean(a.astype(np.float64), axis=0)] if n else [0.0, 0.0]
    return {"duration_actual": round(dur, 3), "samples": int(n), "sample_peak_dbfs": round(peak_db, 2),
            "clipped_samples": clipped, "rms_dbfs": round(rms_db, 2), "silent_ratio": round(silent_ratio, 4),
            "lead_silence_s": round(first_audible, 2), "tail_silence_s": round(tail_silence, 2),
            "dc_offset": [round(x, 5) for x in dc], "loudness_range_rough_db": round(float(np.percentile(fdb, 95) - np.percentile(fdb, 10)), 2) if n >= win else None}


def container_info(path):
    """parse ffmpeg -i stderr for codec/sample rate/channels."""
    cmd = [FFMPEG, "-hide_banner", "-i", str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    err = r.stderr
    info = {"format": None, "codec": None, "sample_rate": None, "channels": None}
    m = re.search(r"Input #0, ([^,]+),", err)
    if m: info["format"] = m.group(1).strip()
    m = re.search(r"Audio: (\w+)[^,]*, (\d+) Hz, ([^,]+)", err)
    if m:
        info["codec"] = m.group(1)
        info["sample_rate"] = int(m.group(2))
        ch = m.group(3).strip()
        info["channels"] = 1 if "mono" in ch else 2 if "stereo" in ch else ch
    return info


def check_decode_integrity(path):
    """full decode with error detection; returns (ok, errors)"""
    cmd = [FFMPEG, "-hide_banner", "-v", "error", "-i", str(path), "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    errs = r.stderr.strip()
    return (r.returncode == 0 and not errs), errs[:800]


def linear_gain_filter(db):
    return f"volume={db:+.3f}dB"


def master_audio(raw_path, out_dir, target_lufs=TARGET_LUFS, max_tp=MAX_TRUE_PEAK, prefix_tmp=None):
    """
    S3 母带：统一 48 kHz 立体声；静态增益到 -16 LUFS；若真峰值超限加前视限幅并迭代校正；
    产出 master.wav (48k/24bit PCM) 与 music_320k.mp3 (48k/320k CBR)。
    返回 measurements dict。
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    master_wav = out_dir / "master.wav"
    mp3 = out_dir / "music_320k.mp3"
    tmp = out_dir / "_tmp_master.wav"
    # step 1: resample & stereo
    rc, o, e = ffmpeg_run(["-i", str(raw_path), "-ar", str(TARGET_SR), "-ac", "2", "-c:a", "pcm_f32le", str(tmp)])
    if rc != 0:
        raise RuntimeError("resample failed: " + e[:500])
    m0 = measure_loudness(tmp)
    if m0["lufs"] is None or m0["true_peak"] is None:
        raise RuntimeError("loudness measure failed: " + e[:500])
    gain = target_lufs - m0["lufs"]
    limiter_used = False
    est_tp = m0["true_peak"] + gain
    limiter_needed = est_tp > max_tp - 0.05
    iterations = []
    base = tmp  # 每次迭代都从统一重采样后的原始信号出发，避免增益/限幅在上一轮产物上重复叠加导致振荡
    cur = tmp
    best = None  # (score, path, measurements)
    limit_margin = 0.6  # 限幅采样峰值相对 max_tp 的余量；真峰值超限时逐步加深，直到采样+插值真峰值都达标
    for it in range(8):
        nxt = out_dir / f"_tmp_it{it}.wav"
        af = linear_gain_filter(gain)
        use_lim = limiter_needed
        if use_lim:
            # 限幅阈值留余量，补偿真峰值与采样峰值差；level=disabled 保持增益
            limit_lin = 10 ** ((max_tp - limit_margin) / 20.0)
            af += f",alimiter=limit={limit_lin:.5f}:attack=5:release=80:level=disabled:asc=1"
            limiter_used = True
        rc, o, e = ffmpeg_run(["-i", str(base), "-af", af, "-ar", str(TARGET_SR), "-ac", "2", "-c:a", "pcm_f32le", str(nxt)])
        if rc != 0:
            raise RuntimeError("master gain failed: " + e[:500])
        m = measure_loudness(nxt)
        iterations.append({"it": it, "gain_db": round(gain, 3), "limiter": use_lim, "limit_margin_db": round(limit_margin, 2),
                           "lufs": m["lufs"], "tp": m["true_peak"]})
        ok_l = abs(m["lufs"] - target_lufs) <= 0.4
        ok_tp = m["true_peak"] <= max_tp + 0.05
        score = abs(m["lufs"] - target_lufs) + (0.0 if ok_tp else 10.0) + max(0.0, m["true_peak"] - max_tp) * 3.0
        if best is None or score < best[0]:
            best = (score, nxt, m)
            cur = nxt
        if ok_l and ok_tp:
            cur = nxt
            break
        # adjust
        if not ok_l:
            gain += (target_lufs - m["lufs"])
        if not ok_tp:
            limiter_needed = True
            if use_lim:
                limit_margin += (m["true_peak"] - max_tp) + 0.1
    if best is not None and cur != best[1]:
        cur = best[1]
    # final write
    rc, o, e = ffmpeg_run(["-i", str(cur), "-ar", str(TARGET_SR), "-ac", "2", "-c:a", "pcm_s24le", "-rf64", "auto", str(master_wav)])
    if rc != 0:
        raise RuntimeError("write master failed: " + e[:500])
    rc, o, e = ffmpeg_run(["-i", str(master_wav), "-codec:a", "libmp3lame", "-b:a", "320k", "-ar", str(TARGET_SR), str(mp3)])
    if rc != 0:
        raise RuntimeError("write mp3 failed: " + e[:500])
    # cleanup temps
    for p in [tmp] + [out_dir / f"_tmp_it{i}.wav" for i in range(8)]:
        try:
            if p.exists():
                p.unlink()
        except Exception:
            pass
    mm = measure_loudness(master_wav)
    mp3m = measure_loudness(mp3)
    return {
        "target_lufs": target_lufs, "max_true_peak": max_tp, "source_lufs": m0["lufs"], "source_true_peak": m0["true_peak"],
        "gain_db": round(gain, 3), "limiter_used": limiter_used, "iterations": iterations,
        "master_lufs": mm["lufs"], "master_true_peak": mm["true_peak"], "master_lra": mm["lra"],
        "mp3_lufs": mp3m["lufs"], "mp3_true_peak": mp3m["true_peak"],
        "sample_rate": TARGET_SR, "master_format": "wav pcm_s24le 48kHz stereo", "mp3_format": "mp3 320kbps CBR 48kHz",
    }