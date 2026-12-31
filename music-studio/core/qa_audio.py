# -*- coding: utf-8 -*-
"""
qa_audio.py — S4 客观 QA：时长、采样率、LUFS、真峰值、削波、静音、文件完整性。
阈值来自 v2 §5：统一 48 kHz；-16 LUFS；真峰值 ≤ -1 dBTP；无削波、无异常静音。
"""
from studio_common import (TARGET_LUFS, MAX_TRUE_PEAK, TARGET_SR, measure_loudness, analyze_pcm,
                           container_info, check_decode_integrity)


def evaluate_track(raw_path, master_wav, mp3, duration_requested):
    checks = {}
    details = {}
    # raw
    ok_raw, err_raw = check_decode_integrity(raw_path)
    raw_ci = container_info(raw_path)
    raw_pcm = analyze_pcm(raw_path, sr=raw_ci["sample_rate"] or TARGET_SR)
    checks["raw_decode_ok"] = ok_raw
    # master
    ok_m, err_m = check_decode_integrity(master_wav)
    m_ci = container_info(master_wav)
    m_pcm = analyze_pcm(master_wav, sr=TARGET_SR)
    m_l = measure_loudness(master_wav)
    checks["master_decode_ok"] = ok_m
    checks["master_48k"] = (m_ci["sample_rate"] == TARGET_SR)
    checks["master_stereo"] = (m_ci["channels"] == 2)
    checks["master_lufs_in_range"] = (m_l["lufs"] is not None and abs(m_l["lufs"] - TARGET_LUFS) <= 0.5)
    checks["master_true_peak_ok"] = (m_l["true_peak"] is not None and m_l["true_peak"] <= MAX_TRUE_PEAK + 0.1)
    checks["master_no_clipping"] = (m_pcm["clipped_samples"] == 0)
    checks["master_not_silent"] = (m_pcm["rms_dbfs"] > -40 and m_pcm["silent_ratio"] < 0.5)
    checks["master_no_long_lead_silence"] = (m_pcm["lead_silence_s"] <= 5.0)
    # mp3
    ok_p, err_p = check_decode_integrity(mp3)
    p_ci = container_info(mp3)
    p_l = measure_loudness(mp3)
    checks["mp3_decode_ok"] = ok_p
    checks["mp3_48k"] = (p_ci["sample_rate"] == TARGET_SR)
    # duration
    d = m_pcm["duration_actual"]
    checks["duration_requested_ok"] = (d >= 0.5 * duration_requested and d <= 1.6 * duration_requested + 2.0)
    status = "pass" if all(checks.values()) else "fail"
    failed = [k for k, v in checks.items() if not v]
    return {
        "status": status,
        "failed_checks": failed,
        "checks": checks,
        "metrics": {
            "duration_requested_s": duration_requested,
            "raw": {**raw_ci, **{k: raw_pcm[k] for k in ("duration_actual", "sample_peak_dbfs", "clipped_samples", "rms_dbfs", "silent_ratio")}},
            "master": {"sample_rate": m_ci["sample_rate"], "channels": m_ci["channels"], "codec": m_ci["codec"],
                        "duration_actual": m_pcm["duration_actual"], "lufs": m_l["lufs"], "true_peak": m_l["true_peak"],
                        "lra": m_l["lra"], "sample_peak_dbfs": m_pcm["sample_peak_dbfs"], "clipped_samples": m_pcm["clipped_samples"],
                        "rms_dbfs": m_pcm["rms_dbfs"], "silent_ratio": m_pcm["silent_ratio"], "lead_silence_s": m_pcm["lead_silence_s"],
                        "tail_silence_s": m_pcm["tail_silence_s"], "dc_offset": m_pcm["dc_offset"]},
            "mp3": {"sample_rate": p_ci["sample_rate"], "channels": p_ci["channels"], "codec": p_ci["codec"],
                     "lufs": p_l["lufs"], "true_peak": p_l["true_peak"]},
        },
        "decode_errors": {"raw": err_raw, "master": err_m, "mp3": err_p},
    }