# -*- coding: utf-8 -*-
"""
workflows.py — 4 个固定模型池模型（全名/slug 标识）的 ComfyUI API 工作流构造器。
所有生成统一走这里；只为模型参数结构做语法适配，不改变同一 master brief 的语义。
"""
import copy

import studio_common as sc

# --------------------------------------------------------------------------- defaults (见 model-registry.json)
SLUG_ACE_STEP = "ace-step-1-5-xl-turbo"
SLUG_MINIMAX = "minimax-music-3"
SLUG_ACE_MUSIC = "ace-music-v1-flash"
SLUG_STABLE_AUDIO = "stable-audio-3-medium-base"

DEFAULTS = {
    SLUG_ACE_STEP: {"steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "shift": 3.0,
                    "encode_cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0,
                    "generate_audio_codes": True, "timesignature": "4"},
    SLUG_MINIMAX: {"steps": 30, "cfg": 1.7, "sampler_name": "euler", "scheduler": "simple", "encode_cfg_scale": 1.7,
                   "top_k": 50, "tile_size": 1536, "overlap": 64},
    SLUG_ACE_MUSIC: {"sampler": "ab3", "steps": 15, "use_abc": False,
                     "music_temperature": 1.0, "music_top_k": 100, "music_top_p": 0.95, "music_repetition_penalty": 1.2},
    SLUG_STABLE_AUDIO: {"steps": 50, "cfg": 7.0, "sampler_name": "lcm", "scheduler": "simple"},
}


def _resolve_override(overrides, slug):
    if not overrides:
        return {}
    if slug in overrides:
        return overrides[slug] or {}
    for k, v in overrides.items():
        try:
            if sc.resolve_model_slug(k) == slug:
                return v or {}
        except KeyError:
            continue
    return {}


def build_workflow(model_id, p):
    """
    p keys: prompt, lyrics, duration, seed, bpm, keyscale, language, filename_prefix, plus optional model overrides in p["overrides"][slug]
    returns (wf, sent) ; sent = dict describing what actually went to the model (prompt_sent / params)
    """
    slug = sc.resolve_model_slug(model_id)
    ov = _resolve_override(p.get("overrides") or {}, slug)
    if slug == SLUG_ACE_STEP:
        return _ace_step(p, ov)
    if slug == SLUG_MINIMAX:
        return _minimax(p, ov)
    if slug == SLUG_ACE_MUSIC:
        return _ace_music(p, ov)
    if slug == SLUG_STABLE_AUDIO:
        return _stable_audio(p, ov)
    raise ValueError(model_id)


def _sent(slug, prompt, lyrics, sent_params):
    return {"model_id": slug, "model_slug": slug, "model_name": sc.model_display_name(slug),
            "prompt_sent": prompt, "lyrics_sent": lyrics, "params": sent_params}


def _ace_step(p, ov):
    d = {**DEFAULTS[SLUG_ACE_STEP], **ov}
    prompt, lyrics, dur, seed = p["prompt"], p.get("lyrics") or "", float(p["duration"]), int(p["seed"])
    bpm, keyscale, lang, prefix = int(p["bpm"]), p["keyscale"], p["language"], p["filename_prefix"]
    kw = dict(clip=["2", 0], tags=prompt, lyrics=lyrics, seed=seed, bpm=bpm, duration=dur, timesignature=d["timesignature"],
              language=lang, keyscale=keyscale, generate_audio_codes=d["generate_audio_codes"], cfg_scale=d["encode_cfg_scale"],
              temperature=d["temperature"], top_p=d["top_p"], top_k=d["top_k"], min_p=d["min_p"])
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "acestep_v1.5_xl_turbo_bf16.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "qwen_0.6b_ace15.safetensors", "clip_name2": "qwen_4b_ace15.safetensors", "type": "ace", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ace_1.5_vae.safetensors"}},
        "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": d["shift"], "sampling": "flow"}},
        "5": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": kw},
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {"class_type": "EmptyAceStep1.5LatentAudio", "inputs": {"seconds": dur, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": seed, "steps": d["steps"], "cfg": d["cfg"],
                                                    "sampler_name": d["sampler_name"], "scheduler": d["scheduler"],
                                                    "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0], "denoise": 1.0}},
        "9": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["9", 0], "filename_prefix": prefix, "format": "flac"}},
    }
    params = {"bpm": bpm, "keyscale": keyscale, "language": lang, "duration": dur, "seed": seed,
              **{k: d[k] for k in ("steps", "cfg", "sampler_name", "scheduler", "shift", "encode_cfg_scale", "temperature",
                                    "top_p", "top_k", "min_p", "generate_audio_codes", "timesignature")}}
    return wf, _sent(SLUG_ACE_STEP, prompt, lyrics, params)


def _minimax(p, ov):
    d = {**DEFAULTS[SLUG_MINIMAX], **ov}
    prompt, lyrics, dur, seed = p["prompt"], p.get("lyrics") or "", float(p["duration"]), int(p["seed"])
    prefix = p["filename_prefix"]
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_music3_dit_int8_convrot.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "minimax_music3_text_encoder_pruned_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_music3_dav.safetensors"}},
        "4": {"class_type": "MiniMaxMusic3TextEncode", "inputs": {"clip": ["2", 0], "caption": prompt, "lyrics": lyrics, "seed": seed,
                                                                  "max_duration": dur, "cfg_scale": d["encode_cfg_scale"], "top_k": d["top_k"]}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptyMiniMaxMusic3LatentAudio", "inputs": {"seconds": dur, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "seed": seed, "steps": d["steps"], "cfg": d["cfg"],
                                                    "sampler_name": d["sampler_name"], "scheduler": d["scheduler"],
                                                    "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0], "denoise": 1.0}},
        "8": {"class_type": "VAEDecodeAudioTiled", "inputs": {"samples": ["7", 0], "vae": ["3", 0], "tile_size": d["tile_size"], "overlap": d["overlap"]}},
        "9": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["8", 0], "filename_prefix": prefix, "format": "flac"}},
    }
    params = {"duration": dur, "seed": seed, "steps": d["steps"], "cfg": d["cfg"], "sampler_name": d["sampler_name"],
              "scheduler": d["scheduler"], "encode_cfg_scale": d["encode_cfg_scale"], "top_k": d["top_k"],
              "tile_size": d["tile_size"], "overlap": d["overlap"]}
    return wf, _sent(SLUG_MINIMAX, prompt, lyrics, params)


def _ace_music(p, ov):
    d = {**DEFAULTS[SLUG_ACE_MUSIC], **ov}
    prompt, lyrics, dur, seed = p["prompt"], p.get("lyrics") or "", float(p["duration"]), int(p["seed"])
    prefix = p["filename_prefix"]
    enc = {"clip": ["1", 1], "caption": prompt, "lyrics": lyrics, "duration": dur, "seed": seed, "use_abc": d["use_abc"],
           "abc": "", "plan_mode": "use supplied plan",
           "music_temperature": d["music_temperature"], "music_top_k": d["music_top_k"], "music_top_p": d["music_top_p"],
           "music_repetition_penalty": d["music_repetition_penalty"]}
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_music_v1_flash_int8_convrot.safetensors"}},
        "2": {"class_type": "TextEncodeAceMusicFlash", "inputs": enc},
        "3": {"class_type": "EmptyAceMusicFlashLatentAudio", "inputs": {"seconds": dur, "batch_size": 1}},
        "4": {"class_type": "SampleAceMusicFlash", "inputs": {"model": ["1", 0], "conditioning": ["2", 0], "seed": seed, "sampler": d["sampler"], "steps": d["steps"]}},
        "5": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["4", 0], "vae": ["1", 2]}},
        "6": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["5", 0], "filename_prefix": prefix, "format": "flac"}},
    }
    params = {"duration": dur, "seed": seed, "sampler": d["sampler"], "steps": d["steps"], "use_abc": d["use_abc"],
              "plan_mode": "use supplied plan", "music_temperature": d["music_temperature"], "music_top_k": d["music_top_k"],
              "music_top_p": d["music_top_p"], "music_repetition_penalty": d["music_repetition_penalty"]}
    return wf, _sent(SLUG_ACE_MUSIC, prompt, lyrics, params)


def _stable_audio(p, ov):
    d = {**DEFAULTS[SLUG_STABLE_AUDIO], **ov}
    prompt, dur, seed = p["prompt"], float(p["duration"]), int(p["seed"])
    prefix = p["filename_prefix"]
    neg = d.get("negative", "")
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "stable_audio_3_medium_base.safetensors"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "t5gemma_b_b_ul2.safetensors", "type": "stable_audio", "device": "default"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "5": {"class_type": "EmptyLatentAudio", "inputs": {"seconds": dur, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "seed": seed, "steps": d["steps"], "cfg": d["cfg"],
                                                    "sampler_name": d["sampler_name"], "scheduler": d["scheduler"],
                                                    "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0], "denoise": 1.0}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["7", 0], "filename_prefix": prefix, "format": "flac"}},
    }
    params = {"duration": dur, "seed": seed, "steps": d["steps"], "cfg": d["cfg"], "sampler_name": d["sampler_name"],
              "scheduler": d["scheduler"], "negative": neg, "weight": "stable_audio_3_medium_base.safetensors"}
    return wf, _sent(SLUG_STABLE_AUDIO, prompt, None, params)


def sanitize_prefix(s):
    """ComfyUI filename_prefix safe (no illegal path chars)."""
    bad = '<>:"|?*\\'
    s = "".join("_" if c in bad else c for c in s)
    return s.strip(" /.")