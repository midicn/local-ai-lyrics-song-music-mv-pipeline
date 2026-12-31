# -*- coding: utf-8 -*-
"""
build_registry.py — 生成 music-studio/models/model-registry.json 与 license-matrix.md
权重 SHA-256 由 build_registry.py --hash 现场计算；许可快照文件 SHA-256 同步记录。
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent
MODELS_ROOT = Path(r"C:\comfyui-models")
LIC_DIR = STUDIO / "models" / "licenses"

POOL = {
    "ace-step-1-5-xl-turbo": {
        "name": "ACE-Step 1.5 XL Turbo",
        "family": "ACE-Step 1.5",
        "provider": "ACE-Music (StepFun / ACE 社区)",
        "role": "基准模型：人声 + 器乐，48 kHz；参与全部主题",
        "weights": [
            "diffusion_models/acestep_v1.5_xl_turbo_bf16.safetensors",
            "text_encoders/qwen_4b_ace15.safetensors",
            "text_encoders/qwen_0.6b_ace15.safetensors",
            "vae/ace_1.5_vae.safetensors",
        ],
        "license": {
            "name": "MIT License",
            "short": "MIT",
            "source_url": "https://huggingface.co/ACE-Music/acestep-v15-xl-turbo",
            "hf_license_tag": "mit",
            "snapshot_files": ["ace-step-1-5-xl-turbo_ACE-Step-1.5-xl-turbo_README.md", "ace-step-1-5-xl-turbo_ACE-Step-1.5_README.md"],
            "commercial_use": "allowed_unconditional",
            "conditions": [
                "保留 MIT 版权与许可声明（分发权重/衍生品时）",
                "建议标注 AI 生成；不保证独占版权",
            ],
            "attribution": "保留 MIT 许可声明（模型卡 README 写明 license: mit，Commercial-Ready）",
            "revenue_threshold": None,
            "service_clause": "无服务化限制（MIT）",
        },
        "capabilities": {
            "vocal": True, "instrumental": True, "lyrics": True, "max_duration_s": 2000.0,
            "native_sample_rate": 48000, "languages": "zh/en/ja/ko/yue 等 40+ 语言代码（节点 language 选项）",
        },
        "comfyui": {
            "loader_nodes": [
                {"class_type": "UNETLoader", "inputs": {"unet_name": "acestep_v1.5_xl_turbo_bf16.safetensors", "weight_dtype": "default"}},
                {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "qwen_0.6b_ace15.safetensors", "clip_name2": "qwen_4b_ace15.safetensors", "type": "ace", "device": "default"}},
                {"class_type": "VAELoader", "inputs": {"vae_name": "ace_1.5_vae.safetensors"}},
            ],
            "encode_nodes": ["ModelSamplingAuraFlow", "TextEncodeAceStepAudio1.5", "EmptyAceStep1.5LatentAudio"],
            "sample_nodes": ["KSampler", "VAEDecodeAudio", "SaveAudioAdvanced"],
            "default_params": {
                "shift": 3.0, "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                "denoise": 1.0, "encode_cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0,
                "min_p": 0.0, "generate_audio_codes": True, "timesignature": "4",
            },
        },
        "release_status_default": "open",
    },
    "minimax-music-3": {
        "name": "MiniMax Music 3",
        "family": "MiniMax Music 3",
        "provider": "MiniMax",
        "role": "人声 + 器乐，原生 44.1 kHz（实测 44100 Hz），最长约 5 分钟；参与全部主题",
        "weights": [
            "diffusion_models/minimax_music3_dit_int8_convrot.safetensors",
            "text_encoders/minimax_music3_text_encoder_pruned_int8_convrot.safetensors",
            "vae/minimax_music3_dav.safetensors",
        ],
        "license": {
            "name": "MiniMax-Music3 Community License",
            "short": "MiniMax-Music3 Community",
            "source_url": "https://huggingface.co/MiniMaxAI/MiniMax-Music3",
            "hf_license_tag": "other (minimax-music3-community)",
            "snapshot_files": ["minimax-music-3_MiniMax-Music3_LICENSE.txt", "minimax-music-3_MiniMax-Music3_README.md"],
            "commercial_use": "allowed_with_conditions",
            "conditions": [
                "商用须在产品/服务界面显著展示 “MiniMax-Music3”（LICENSE §3.1）",
                "你及关联方年度总收入超过 2000 万美元须事先取得 MiniMax 书面授权（api@minimax.io，§3.2）",
                "向第三方提供可生成输出的产品或托管服务，须部署并维护防止违规使用的技术与管理保障措施（§4）",
                "保留版权与许可声明；遵守 Exhibit A 可接受使用政策；不得侵犯第三方知识产权",
                "建议标注 AI 生成；不保证独占版权",
            ],
            "attribution": "界面显著展示 “MiniMax-Music3”",
            "revenue_threshold": "USD 20,000,000 年收入（超出需书面授权）",
            "service_clause": "允许托管/服务化，但须满足 §4 安全保障；年收入 > 2000 万美元另行授权",
            "upstream": "文本编码器基于 Qwen3-8B（Apache-2.0）；DiT 改自 Stable Audio tools（MIT）；VAE 改自 DAC（MIT）",
        },
        "capabilities": {
            "vocal": True, "instrumental": True, "lyrics": True, "max_duration_s": 360.0,
            "native_sample_rate": 44100, "languages": "中/英为主，多语种演唱（按 caption/lyrics 指定）",
        },
        "comfyui": {
            "loader_nodes": [
                {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_music3_dit_int8_convrot.safetensors", "weight_dtype": "default"}},
                {"class_type": "CLIPLoader", "inputs": {"clip_name": "minimax_music3_text_encoder_pruned_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
                {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_music3_dav.safetensors"}},
            ],
            "encode_nodes": ["MiniMaxMusic3TextEncode", "ConditioningZeroOut", "EmptyMiniMaxMusic3LatentAudio"],
            "sample_nodes": ["KSampler", "VAEDecodeAudioTiled", "SaveAudioAdvanced"],
            "default_params": {
                "steps": 30, "cfg": 1.7, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0,
                "encode_cfg_scale": 1.7, "top_k": 50, "tile_size": 1536, "overlap": 64,
            },
        },
        "release_status_default": "open",
    },
    "ace-music-v1-flash": {
        "name": "ACE Music V1 Flash INT8",
        "family": "ACE Music v1 Flash",
        "provider": "TimeDomain, Inc. (ACE Music)",
        "role": "人声 + 器乐，48 kHz，最长 600 s；公开下载暂 pending_review",
        "weights": ["checkpoints/ace_music_v1_flash_int8_convrot.safetensors"],
        "license": {
            "name": "ACE Music v1 Flash Community License Agreement",
            "short": "ACE Music v1 Flash Community",
            "source_url": "https://huggingface.co/ACE-Music/ACE-Music-V1-Flash",
            "hf_license_tag": "other (ace-music-v1-flash-community-license)",
            "snapshot_files": ["ace-music-v1-flash_ACE-Music-V1-Flash_LICENSE.txt", "ace-music-v1-flash_ACE-Music-V1-Flash_LICENSE-APACHE-2.0.txt", "ace-music-v1-flash_ACE-Music-V1-Flash_README.md"],
            "commercial_use": "allowed_with_conditions",
            "conditions": [
                "商用允许，但年收入首次超过 500,000 美元须在 30 天内书面通知 support@acemusic.ai，可继续运行 90 天，之后需另行书面授权（§4.2）",
                "以「按提示词/歌词生成音乐或音频」为主要目的对外提供服务（API/SDK/推理托管/音乐生成网站或应用）无论收入多少均需另行书面授权；例外：产品主要目的非音乐生成（游戏/视频编辑器/助手）、纯人工按单交付成品且无自助访问的制作服务、免费非营利研究演示（§4.3）",
                "署名词：任何对他人可用的产品/服务须展示 “ACE Music” 并链接 https://acemusic.ai（GUI 界面/README/帮助信息或版本输出）；分发权重时附 NOTICE 文本（§3）",
                "不得用输出训练/蒸馏其他 AI 模型；不得模仿真实歌手声音（Exhibit A）",
                "建议标注 AI 生成；不保证独占版权；单个音频输出无需加署名链接（§3）",
            ],
            "attribution": "展示 “ACE Music” 并链接 https://acemusic.ai；NOTICE: “ACE Music v1 Flash is licensed under the ACE Music v1 Flash Community License Agreement, Copyright © 2026 TimeDomain, Inc. All Rights Reserved.”",
            "revenue_threshold": "USD 500,000 年收入（超出须通知并在 90 天后取得书面授权）",
            "service_clause": "音乐生成服务化需另行书面授权（whatever your revenue）；游戏/视频编辑器/助手等嵌入式用途、纯人工制作交付、免费研究演示除外",
            "upstream": "语言模型派生自 Qwen3.5-2B-Base（Apache-2.0）；仓库代码为 Apache-2.0（与权重许可分离）",
        },
        "capabilities": {
            "vocal": True, "instrumental": True, "lyrics": True, "max_duration_s": 600.0,
            "native_sample_rate": 48000, "languages": "30 种语言或纯器乐（caption 指定）",
        },
        "comfyui": {
            "loader_nodes": [{"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_music_v1_flash_int8_convrot.safetensors"}}],
            "encode_nodes": ["TextEncodeAceMusicFlash", "EmptyAceMusicFlashLatentAudio"],
            "sample_nodes": ["SampleAceMusicFlash", "VAEDecodeAudio", "SaveAudioAdvanced"],
            "default_params": {
                "sampler": "ab3", "steps": 15, "use_abc": False, "plan_mode": "use supplied plan / generate",
                "encode_defaults": {"music_temperature": 1.0, "music_top_k": 100, "music_top_p": 0.95, "music_repetition_penalty": 1.2},
            },
        },
        "release_status_default": "pending_review",
    },
    "stable-audio-3-medium-base": {
        "name": "Stable Audio 3 Medium Base",
        "family": "Stable Audio 3 Medium",
        "provider": "Stability AI",
        "role": "纯器乐/氛围/音效；不支持人声/歌词；仅器乐主题参与对比",
        "weights": [
            "checkpoints/stable_audio_3_medium_base.safetensors",
            "text_encoders/t5gemma_b_b_ul2.safetensors",
        ],
        "fixed_weight": "checkpoints/stable_audio_3_medium_base.safetensors",
        "forbidden_weights": ["checkpoints/stable_audio_3_medium.safetensors"],
        "license": {
            "name": "Stability AI Community License Agreement",
            "short": "Stability AI Community",
            "source_url": "https://huggingface.co/stabilityai/stable-audio-3-medium-base",
            "hf_license_tag": "other (stabilityai-community)",
            "snapshot_files": ["stable-audio-3-medium-base_Stable-Audio-3-medium-base_LICENSE.md", "stable-audio-3-medium-base_Stable-Audio-3-medium-base_NOTICE", "stable-audio-3-medium-base_Stable-Audio-3-medium-base_LICENSE_GEMMA.md", "stable-audio-3-medium-base_Stable-Audio-3-medium-base_README.md"],
            "commercial_use": "allowed_with_conditions",
            "conditions": [
                "研究/非商用免费；个人年/关联方合计年收入低于 100 万美元可免费商用；超过 100 万美元许可终止，须向 stability.ai/enterprise 申请企业授权（§III）",
                "商用用途须在 https://stability.ai/community-license 注册（§III）",
                "分发材料/衍生品/基于其的产品服务：附许可副本、NOTICE 文本、并在网站/界面/博客/文档显著展示 “Powered by Stability AI”（§III.a）",
                "不得用模型或其输出创建/改进基础生成式 AI 模型（§III.b）",
                "输出归你所有（在适用法律允许范围内）；须遵守 Stability AUP 与法律；建议标注 AI 生成；不保证独占版权",
            ],
            "attribution": "“Powered by Stability AI”；NOTICE: “This Stability AI Model is licensed under the Stability AI Community License, Copyright © Stability AI Ltd. All Rights Reserved”",
            "revenue_threshold": "USD 1,000,000 年收入（超出许可终止，需企业授权）",
            "service_clause": "允许商用（含托管的服务/API），须注册并在超 100 万美元年收入时取得企业授权",
            "upstream": "文本编码器 t5gemma-b-b-ul2 适用 Gemma Terms（LICENSE_GEMMA.md）",
        },
        "capabilities": {
            "vocal": False, "instrumental": True, "lyrics": False, "max_duration_s": 1000.0,
            "native_sample_rate": 44100, "languages": "英文提示词；只生成纯器乐/氛围/音效",
        },
        "comfyui": {
            "loader_nodes": [
                {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "stable_audio_3_medium_base.safetensors"}},
                {"class_type": "CLIPLoader", "inputs": {"clip_name": "t5gemma_b_b_ul2.safetensors", "type": "stable_audio", "device": "default"}},
            ],
            "encode_nodes": ["CLIPTextEncode", "EmptyLatentAudio"],
            "sample_nodes": ["KSampler", "VAEDecodeAudio", "SaveAudioAdvanced"],
            "default_params": {
                "steps": 50, "cfg": 7.0, "sampler_name": "lcm", "scheduler": "simple", "denoise": 1.0,
                "note": "取自官方模板 audio_stable_audio_3_medium_base.json 的 Base 子图默认值；蒸馏版参数（8 步/cfg 1）不适用于 Base",
            },
        },
        "release_status_default": "open",
    },
}

EXCLUDED = [
    {"path": "checkpoints/stable_audio_3_medium.safetensors", "reason": "Stable Audio 3 Medium 蒸馏版；生产禁用（Base 已固定）"},
    {"path": "checkpoints/yue2_3b_int8_convrot.safetensors", "reason": "YuE2 非商用许可，不进入主轴"},
    {"path": "checkpoints/yue2_rs_ftw_4.6b_bf16.safetensors", "reason": "YuE2 非商用许可，不进入主轴"},
    {"path": "vae/YuE2-VAE-RS-x3_v2.safetensors", "reason": "YuE2 组件，不进入主轴"},
    {"path": "vae/YuE2-VAE-RS-x3_v3.2.safetensors", "reason": "YuE2 组件，不进入主轴"},
    {"path": "audio_encoders/sheetsage2_bf16.safetensors", "reason": "SheetSage2 CC BY-NC / BY-NC-SA，不进入主轴"},
    {"path": "custom_nodes/comfyui-yue2-vae-rs", "reason": "YuE2 相关节点，不调用"},
    {"path": "vae/ltx-2.5-audio-vae-bf16.safetensors", "reason": "视频音轨 VAE，不能独立出歌"},
    {"path": "vae/minimax_h3_audio_vae_fp32.safetensors", "reason": "视频音轨 VAE，不能独立出歌"},
]


def sha256_file(p: Path, chunk=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hash", action="store_true", help="重新计算权重 SHA-256（较慢）")
    args = ap.parse_args()
    cache_path = STUDIO / "models" / ".weights-hash-cache.json"
    cache = {}
    if cache_path.exists() and not args.hash:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    models = []
    for mid, m in POOL.items():
        wl = []
        for rel in m["weights"]:
            p = MODELS_ROOT / Path(rel.replace("/", "\\"))
            st = p.stat()
            key = rel
            ent = cache.get(key)
            if not ent or ent["bytes"] != st.st_size or ent["mtime"] != int(st.st_mtime):
                ent = {"sha256": sha256_file(p), "bytes": st.st_size, "mtime": int(st.st_mtime)}
                cache[key] = ent
                print("hashed", rel, ent["sha256"][:16])
            wl.append({"rel": rel, "path": str(p), "bytes": st.st_size,
                       "gib": round(st.st_size / (1024 ** 3), 3), "sha256": ent["sha256"]})
        lic = dict(m["license"])
        snaps = []
        for s in lic["snapshot_files"]:
            sp = LIC_DIR / s
            if sp.exists():
                snaps.append({"file": "licenses/" + s, "bytes": sp.stat().st_size, "sha256": sha256_file(sp)})
            else:
                snaps.append({"file": "licenses/" + s, "missing": True})
        lic["snapshots"] = snaps
        lic["retrieved"] = "2026-12-29"
        entry = {k: v for k, v in m.items() if k != "license"}
        entry.update({"id": mid, "license": lic,
                      "weights": wl,
                      "weights_total_bytes": sum(w["bytes"] for w in wl),
                      "weights_total_gib": round(sum(w["bytes"] for w in wl) / (1024 ** 3), 2)})
        models.append(entry)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    registry = {
        "schema": "music-studio/model-registry/v2",
        "version": "2.0.0",
        "updated": datetime.date.today().isoformat(),
        "project": "AI 音乐工坊与教学管线（music-studio）",
        "authoritative_plan": "AI音乐工坊与教学管线总规划-v3.md",
        "id_map": "models/model-id-map.json",
        "policy": {
            "local_only": True, "no_online_models": True, "weights_in_project": False,
            "vocal_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
            "instrumental_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"],
            "stable_audio_fixed_weight": "checkpoints/stable_audio_3_medium_base.safetensors",
            "stable_audio_forbidden_weight": "checkpoints/stable_audio_3_medium.safetensors",
            "ace_music_public_download_default": "pending_review",
            "disclaimer": "模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权；不要写“绝对无版权风险”",
        },
        "comfyui": {"root": r"C:\comfyui", "version_checked": "0.50.0", "host": "http://127.0.0.1:8188",
                    "models_root": str(MODELS_ROOT), "extra_model_paths": r"C:\comfyui\extra_model_paths.yaml"},
        "models": models,
        "excluded": EXCLUDED,
    }
    (STUDIO / "models" / "model-registry.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
    # license matrix
    lines = ["# 模型许可矩阵（license-matrix）", "", "> 更新：%s；权威登记见 `model-registry.json`，原文快照在 `licenses/`。" % datetime.date.today().isoformat(), "",
             "| 模型 slug | 模型 | 许可 | 免费商用条件 | 营收门槛 | 服务化 / 托管 | 署名要求 | 默认公开状态 |", "|---|---|---|---|---|---|---|---|"]
    for m in models:
        l = m["license"]
        lines.append("| {id} | {name} | {lic} | {cu} | {rt} | {sc} | {at} | {rs} |".format(
            id=m["id"], name=m["name"], lic=l["name"],
            cu="允许（无条件）" if l["commercial_use"] == "allowed_unconditional" else "允许（附条件）",
            rt=l["revenue_threshold"] or "无", sc=l["service_clause"].replace("|", "/"),
            at=l["attribution"].replace("|", "/"), rs=m["release_status_default"]))
    lines += ["", "## 统一对外口径", "- 模型许可允许免费商用（附条件）；建议标注 AI 生成；不保证独占版权。",
              "- ACE Music V1 Flash INT8（`ace-music-v1-flash`）输出：生成、对比、教学照常，公开素材库下载默认 `pending_review`，待核对许可/取得授权后再放开。",
              "- Stable Audio 3 Medium Base（`stable-audio-3-medium-base`）只使用 `stable_audio_3_medium_base.safetensors`（Base），严禁调用蒸馏版 `stable_audio_3_medium.safetensors`；仅参与器乐主题。",
              "- 原生采样率：ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 为 48000 Hz；MiniMax Music 3 / Stable Audio 3 Medium Base 实测为 44100 Hz（母带统一重采样 48000 Hz）。",
              "- 许可原文快照（2026-12-29 经 hf-mirror.com 取得）：",
              ]
    for m in models:
        for s in m["license"]["snapshots"]:
            lines.append("  - %s — `%s` sha256 `%s`" % (m["id"], s["file"], s.get("sha256", "MISSING")))
    (STUDIO / "models" / "license-matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("registry OK", len(models), "models; total GiB", sum(m["weights_total_gib"] for m in models))


if __name__ == "__main__":
    main()