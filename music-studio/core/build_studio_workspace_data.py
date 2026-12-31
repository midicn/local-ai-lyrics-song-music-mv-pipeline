# -*- coding: utf-8 -*-
"""Generate data files used by the studio.midicn.com workbench & pipeline pages.

Reads the canonical site-data JSON (written by build_catalog.py) and appends:
  - pipelines.json      five reproducible demonstration pipelines + storyboard templates
  - project-schema.json JSON Schema for .midicn-project.json
  - demo-projects.json  ten 15-second workbench demo projects from batch-01 best picks

Every model is referred to by its exact display name and slug; legacy short codes are
never emitted. Run standalone or via build_site_projection.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

NOW_ISO = sc.now_iso

TEMPLATES = [
    {
        "id": "shots-3x5", "title": "3 镜 × 5 秒 · 15 秒示例", "title_en": "3 shots × 5 s · 15 s demo",
        "shot_count": 3, "shot_s": 5.0, "duration_s": 15.0, "aspect": "16:9",
        "resolution": {"width": 1280, "height": 720}, "fps": 24, "use": "demo",
    },
    {
        "id": "shots-7x4", "title": "7 镜 × 4 秒 · 28 秒商业 Hook", "title_en": "7 shots × 4 s · 28 s commercial hook",
        "shot_count": 7, "shot_s": 4.0, "duration_s": 28.0, "aspect": "16:9",
        "resolution": {"width": 1280, "height": 720}, "fps": 24, "use": "hook",
    },
    {
        "id": "shots-12x4", "title": "12 镜 × 4 秒 · 48 秒示范 MV", "title_en": "12 shots × 4 s · 48 s showcase MV",
        "shot_count": 12, "shot_s": 4.0, "duration_s": 48.0, "aspect": "16:9",
        "resolution": {"width": 1280, "height": 720}, "fps": 24, "use": "mv",
    },
    {
        "id": "shots-8x6", "title": "8 镜 × 6 秒 · 48 秒叙事版", "title_en": "8 shots × 6 s · 48 s narrative",
        "shot_count": 8, "shot_s": 6.0, "duration_s": 48.0, "aspect": "16:9",
        "resolution": {"width": 1280, "height": 720}, "fps": 24, "use": "mv",
    },
    {
        "id": "hook-vertical-15s", "title": "3 镜 × 5 秒 · 15 秒竖屏 Hook", "title_en": "3 shots × 5 s · 15 s vertical hook",
        "shot_count": 3, "shot_s": 5.0, "duration_s": 15.0, "aspect": "9:16",
        "resolution": {"width": 720, "height": 1280}, "fps": 24, "use": "vertical",
    },
]

PIPELINE_SPECS = [
    {
        "id": "vocal-pop-48s", "title": "人声流行 · 48 秒 12 镜示范", "title_en": "Vocal pop · 48 s / 12 shots",
        "kind": "vocal", "theme_id": "1-01", "template_id": "shots-12x4", "shot_count": 12, "shot_s": 4.0,
        "summary": "华语流行人声：3 个本地音乐模型同题对比 → 自动评审与歌词完整度门禁 → 最佳配选角 → 12 镜、48 秒示范 MV → 许可卡与教程。",
        "summary_en": "Mandarin pop vocal: 3 local music models on the same brief, automated review and full-lyric gate, best-pick MV with 12 shots / 48 s, then licence cards and tutorial.",
        "music_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
    },
    {
        "id": "vocal-folk-48s", "title": "人声民谣 · 48 秒 12 镜示范", "title_en": "Vocal folk · 48 s / 12 shots",
        "kind": "vocal", "theme_id": "4-01", "template_id": "shots-12x4", "shot_count": 12, "shot_s": 4.0,
        "summary": "城市民谣叙事：保留完整歌词与演唱，用同一套本地多模型对比找出歌词不漏唱的首选，再进入 12 镜城市影像。",
        "summary_en": "Urban folk narrative: keep the full lyric and vocal, use the same local multi-model comparison to find a take that sings every line, then build the 12-shot city MV.",
        "music_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
    },
    {
        "id": "kids-animation-48s", "title": "儿歌动画 · 48 秒 12 镜示范", "title_en": "Kids animation · 48 s / 12 shots",
        "kind": "vocal", "theme_id": "17-01", "template_id": "shots-12x4", "shot_count": 12, "shot_s": 4.0,
        "summary": "低龄儿歌：短句、重复副歌、明亮情绪；同样走 3 模型对比与歌词 100% 门禁，画面采用童话感 12 镜。",
        "summary_en": "Children's song: short lines, repeated chorus and bright mood; same 3-model comparison and 100% lyric gate with a storybook 12-shot sequence.",
        "music_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
    },
    {
        "id": "commercial-hook-28s", "title": "商业短视频 Hook · 28 秒 7 镜示范", "title_en": "Commercial hook · 28 s / 7 shots",
        "kind": "vocal", "theme_id": "18-01", "template_id": "shots-7x4", "shot_count": 7, "shot_s": 4.0,
        "summary": "品牌短视频 Hook：约 30 秒全长，切片为 7 镜 × 4 秒 = 28 秒，突出首句记忆点、商品信息与可授权检查。",
        "summary_en": "Brand short-video hook: a roughly 30 s track excerpted as 7 shots × 4 s = 28 s, foregrounding the opening hook, product message and licence checks.",
        "music_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
    },
    {
        "id": "instrumental-theme-48s", "title": "器乐主题 · 48 秒 12 镜示范", "title_en": "Instrumental theme · 48 s / 12 shots",
        "kind": "instrumental", "theme_id": "11-01", "template_id": "shots-12x4", "shot_count": 12, "shot_s": 4.0,
        "summary": "纯器乐与情绪配乐：4 个本地音乐模型同题对比（含纯器乐的 Stable Audio 3 Medium Base），无歌词，以每镜氛围字幕组接。",
        "summary_en": "Instrumental and mood scoring: 4 local music models compared on one brief (including instrumental-only Stable Audio 3 Medium Base), with per-shot mood captions.",
        "music_models": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"],
    },
]

VISUAL_SLOTS = [
    {
        "slot": "keyframe", "name": "Z-Image Turbo", "version": "z_image_turbo_nvfp4 · 8 steps",
        "role": "每镜起始关键帧", "license": "Apache-2.0 / Tongyi-MAI 条款（以模型卡为准）",
        "source_url": "", "required": True,
    },
    {
        "slot": "video", "name": "LTX-2.5 22B distilled NVFP4", "version": "two-stage i2v · 1280×704",
        "role": "图生视频（每镜连续运动）", "license": "LTX-2.5 社区许可（商用附条件，以官方许可原文为准）",
        "source_url": "", "required": True,
    },
    {
        "slot": "lyric-asr", "name": "faster-whisper-small", "version": "faster-whisper 1.2.1 · small",
        "role": "人声歌词完整度门禁与字幕时间轴", "license": "MIT（faster-whisper）；Whisper small 权重遵循上游 MIT",
        "source_url": "", "required": True,
    },
    {
        "slot": "mux-subtitles", "name": "FFmpeg + Noto Serif SC / Noto Sans SC", "version": "ffmpeg 9.0.2 · libass",
        "role": "母带、字幕烧录与成片合成", "license": "FFmpeg LGPL/GPL（按其构建条款）；Noto CJK 字体 SIL OFL 1.1",
        "source_url": "", "required": True,
    },
]


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def elapsed_stats(lib, model_slug):
    vals = []
    for a in lib.get("assets", []):
        if a.get("model_slug") == model_slug and isinstance(a.get("elapsed_s"), (int, float)):
            vals.append(round(float(a["elapsed_s"]), 2))
    if not vals:
        return {"min": None, "max": None, "n": 0, "scope": "batch-01 未记录"}
    return {"min": min(vals), "max": max(vals), "n": len(vals),
            "scope": "batch-01 单曲实测耗时（含模型加载/推理/保存，硬件与主题而异）"}


def model_defaults(registry, slug):
    for m in registry.get("models", []):
        if m.get("id") == slug:
            return (m.get("comfyui") or {}).get("default_params") or {}
    return {}


def build_pipelines(data_dir: Path, lib, registry, idx):
    theme_by_id = {t["id"]: t for t in idx.get("themes", [])}
    home = load(data_dir / "home.json")
    downloads = load(data_dir / "downloads.json")
    downloads_status = downloads.get("status") or ("uploaded_release_verified" if downloads.get("uploaded") else "packaged_local_pending_upload")
    model_by_slug = {m["slug"]: m for m in home.get("models", [])}
    pipelines = []
    for spec in PIPELINE_SPECS:
        theme = theme_by_id.get(spec["theme_id"], {})
        slots = []
        music_defaults = {}
        for slug in spec["music_models"]:
            hm = model_by_slug.get(slug, {})
            mreg = next((m for m in registry.get("models", []) if m.get("id") == slug), {})
            slots.append({
                "slot": "music-" + slug,
                "kind": "music",
                "name": hm.get("name") or mreg.get("name") or slug,
                "model_slug": slug,
                "role": hm.get("role") or mreg.get("role") or "",
                "license": hm.get("license") or "",
                "short": hm.get("short") or "",
                "commercial_use": hm.get("commercial_use") or "",
                "release_default": hm.get("release_default") or "",
                "source_url": hm.get("source_url") or "",
                "required": slug != "ace-music-v1-flash",
                "note": "输出默认 pending_review，人工复核前不公开下载" if slug == "ace-music-v1-flash" else (
                    "仅器乐主题参与对比，不支持人声/歌词" if slug == "stable-audio-3-medium-base" else ""),
                "observed_elapsed_s": elapsed_stats(lib, slug),
            })
            music_defaults[slug] = model_defaults(registry, slug)
        for s in VISUAL_SLOTS:
            slots.append(dict(s, kind="visual" if s["slot"] in {"keyframe", "video"} else "support"))
        steps = [
            {
                "id": "topic-card", "number": 0, "title": "主题卡", "title_en": "Topic card",
                "role": "input",
                "description": "从七维标签（用途、风格、地域、形式、情绪、MV 场景、规格）确定主题卡与歌词/曲式；本步不调用在线 LLM。",
                "description_en": "Lock the topic card and lyric/form from seven tag dimensions; no online LLM is called in this step.",
                "inputs": ["七维标签", "歌词草稿或器乐情绪方向"],
                "outputs": ["theme.json", "lyrics/lyrics.txt", "prompts/master.md"],
                "models": [],
                "params": {"duration_s": theme.get("duration_requested_s"), "bpm": theme.get("bpm"),
                           "keyscale": theme.get("keyscale"), "vocal": theme.get("vocal")},
            },
            {
                "id": "compile-prompts", "number": 1, "title": "编译模型提示词", "title_en": "Compile model prompts",
                "role": "prepare",
                "description": "用同一份 master brief 编译每个模型入口提示词，保持语义、seed、时长、BPM 与调性一致，确保对比公平。",
                "description_en": "Compile one entry prompt per model from the same master brief, keeping semantics, seed, duration, BPM and key aligned for a fair comparison.",
                "inputs": ["prompts/master.md", "model-registry"],
                "outputs": ["prompts/<model-slug>.txt ×" + str(len(spec["music_models"]))],
                "models": [], "params": {"shared_seed": True},
            },
            {
                "id": "generate-music", "number": 2, "title": "同题多模型生成", "title_en": "Multi-model generation",
                "role": "generate",
                "description": "逐个本地模型生成同一主题：统一时长/调性/seed，记录模型权重、参数、耗时与原始输出。",
                "description_en": "Generate the same topic with each local model, recording weights, parameters, elapsed time and raw output.",
                "inputs": ["主题提示词", "歌词", "seed / BPM / keyscale"],
                "outputs": ["raw.flac", "recipe.json", "workflow.json"],
                "models": [s for s in slots if s["kind"] == "music"],
                "params": {"defaults": music_defaults, "model_order": spec["music_models"]},
            },
            {
                "id": "master-qa", "number": 3, "title": "母带与客观 QA", "title_en": "Mastering & objective QA",
                "role": "review",
                "description": "统一母带到 48 kHz 立体声、-16 LUFS 附近与真峰值 ≤ -1 dBTP；跑客观 QA 硬门禁；人声主题用本地 ASR 检查歌词 100% 行覆盖。",
                "description_en": "Master to 48 kHz stereo near -16 LUFS and ≤ -1 dBTP true peak; run objective QA gates; for vocals use local ASR to require every lyric line to be sung.",
                "inputs": ["raw.flac", "lyrics/lyrics.txt"],
                "outputs": ["master.wav", "music_320k.mp3", "qa.json", "review/lyric-check.json"],
                "models": [s for s in slots if s["slot"] in {"lyric-asr", "mux-subtitles"}],
                "params": {"target_lufs": -16.0, "true_peak_dbtp": -1.0, "sample_rate": 48000,
                           "lyric_gate": "100% 行被唱到"},
            },
            {
                "id": "compare-best-pick", "number": 4, "title": "自动评审与首选", "title_en": "Review & best pick",
                "role": "review",
                "description": "按贴合度、编曲层次、人声/旋律、动态情绪、瑕疵控制五维打分并排序；同时给出自动首选 best_pick 与只在 open + QA + 歌词门禁曲目中排序的 public_best_pick。",
                "description_en": "Score five dimensions (fit, arrangement, vocal/melody, dynamics, flaw control); publish best_pick and public_best_pick (open + QA + lyric gate only).",
                "inputs": ["每模型 master.wav / QA / lyric-check"],
                "outputs": ["review/compare.json", "review/compare.md", "review/best-pick.json"],
                "models": [],
                "params": {"dimensions": ["贴合度", "编曲层次", "人声/旋律", "动态情绪", "瑕疵控制"],
                           "method": "自动声学代理评审（非人工试听）"},
            },
            {
                "id": "mv-production", "number": 5, "title": "关键帧 → 视频 → 字幕", "title_en": "Keyframes → video → subtitles",
                "role": "generate",
                "description": "仅最佳配进入画面：每镜生成起始关键帧，再用两阶段图生视频；人声字幕取本地 ASR 对齐时间轴，器乐使用每镜氛围字幕；最后烧录合成并 QA。",
                "description_en": "Only the best pick enters visuals: one keyframe per shot, two-stage image-to-video, ASR-aligned lyric subtitles for vocals or mood captions for instrumentals, burn-in and QA.",
                "inputs": ["最佳配 master.wav", "分镜表", "歌词时间轴"],
                "outputs": ["mv/final/<tid>_mv.mp4", "cover.jpg", "storyboard.md", "mv/qa.json", "subs.ass"],
                "models": [s for s in slots if s["kind"] in {"visual", "support"}],
                "params": {"width": 1280, "height": 704, "fps": 24,
                           "shot_count": spec["shot_count"], "shot_s": spec["shot_s"],
                           "total_s": spec["shot_count"] * spec["shot_s"]},
            },
            {
                "id": "package-publish", "number": 6, "title": "素材打包与发布门禁", "title_en": "Package & publishing gate",
                "role": "export",
                "description": "生成素材卡、许可卡、教程、25 秒预览与 15 秒 MV 预告；完整下载包走 GitHub Releases；pending_review 项不公开下载、不可加入导出。",
                "description_en": "Write asset cards, licence cards, tutorial, 25 s preview and 15 s MV teaser; full bundles via GitHub Releases; pending_review stays locked from downloads and export.",
                "inputs": ["asset cards", "tutorial", "preview", "Release bundles"],
                "outputs": ["site-data/*.json", "downloads.json", "previews/*.mp3", "previews/*_teaser_15s.mp4"],
                "models": [],
                "params": {"preview_s": 25, "teaser_s": 15, "release_tag": "studio-batch-01",
                           "downloads_status": downloads_status},
            },
        ]
        pipelines.append({
            "id": spec["id"],
            "version": "1.0.0",
            "title": spec["title"],
            "title_en": spec["title_en"],
            "kind": spec["kind"],
            "summary": spec["summary"],
            "summary_en": spec["summary_en"],
            "theme_id": spec["theme_id"],
            "theme_title": theme.get("title", ""),
            "theme_title_en": theme.get("title_en") or theme.get("title", ""),
            "category_slug": theme.get("category_slug", ""),
            "category_name": theme.get("category_name", ""),
            "category_name_en": theme.get("category_name_en", ""),
            "template_id": spec["template_id"],
            "duration_s": spec["shot_count"] * spec["shot_s"],
            "shot_count": spec["shot_count"],
            "shot_s": spec["shot_s"],
            "aspect": "16:9",
            "resolution": {"width": 1280, "height": 704},
            "fps": 24,
            "music_models": spec["music_models"],
            "model_slots": slots,
            "steps": steps,
            "hardware": {
                "reference": "单卡 24GB 显存级笔记本（batch-01 本地实测环境）",
                "comfyui": "0.50.0",
                "reference_vram_gb": 24,
                "note": "8–12GB 预算优先第三方 API BYOK 或按 /deploy/ 分档说明；16GB 可尝试较小量化模型；24GB 级才能较稳地跑本批次四模型池。",
            },
            "release": {
                "preview_s": 25, "teaser_s": 15,
                "open_policy": "QA 通过 + 歌词门禁 + 模型许可允许且非 pending_review",
                "pending_policy": "ace-music-v1-flash 输出默认 pending_review：可试听，锁定下载与导出，等待人工复核",
                "downloads_status": downloads_status,
            },
            "license_notice": "全部音乐模型许可允许免费商用（附条件）；商用前按各模型许可原文核对署名、营收门槛与服务化条款；不保证独占版权，建议标注 AI 生成。",
        })
    return {
        "schema": "midicn.studio.pipelines/v1",
        "generated_at": NOW_ISO(),
        "count": len(pipelines),
        "scope": "batch-01 示范管线；覆盖 22 个主题分类中的人声/儿歌/商业 Hook/器乐四类代表路线，其余主题沿用同一 S0–S6 流程。",
        "templates": TEMPLATES,
        "pipelines": pipelines,
    }


def build_project_schema():
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://studio.midicn.com/data/project-schema.json",
        "title": "AI 音乐工坊项目文件 .midicn-project.json",
        "description": "工作台的本地项目格式。项目只保存在用户浏览器 localStorage/文件系统；不包含 API Key、不上传服务器。",
        "type": "object",
        "required": ["schema", "project_version", "id", "name", "pipeline_id", "pipeline_version",
                     "theme", "template_id", "duration_s", "aspect", "resolution", "fps",
                     "score", "visual", "shots", "subtitles", "subtitle_style", "export",
                     "model_slots", "usage_log", "provenance", "updated_at"],
        "properties": {
            "schema": {"const": "midicn.studio.project/v1"},
            "project_version": {"type": "integer", "const": 1},
            "id": {"type": "string", "minLength": 1},
            "name": {"type": "string", "minLength": 1, "maxLength": 120},
            "created_at": {"type": "string"},
            "updated_at": {"type": "string"},
            "pipeline_id": {"type": "string", "minLength": 1},
            "pipeline_version": {"type": "string"},
            "theme": {
                "type": "object",
                "required": ["title"],
                "properties": {
                    "theme_id": {"type": ["string", "null"]},
                    "title": {"type": "string"},
                    "title_en": {"type": "string"},
                    "category_slug": {"type": "string"},
                    "category_name": {"type": "string"},
                    "category_name_en": {"type": "string"},
                    "vocal": {"type": ["boolean", "null"]},
                    "bpm": {"type": ["number", "null"]},
                    "keyscale": {"type": ["string", "null"]},
                },
            },
            "template_id": {"type": "string", "minLength": 1},
            "duration_s": {"type": "number", "minimum": 1, "maximum": 600},
            "aspect": {"enum": ["16:9", "9:16", "1:1"]},
            "resolution": {
                "type": "object", "required": ["width", "height"],
                "properties": {"width": {"type": "integer", "minimum": 64, "maximum": 3840},
                               "height": {"type": "integer", "minimum": 64, "maximum": 3840}},
            },
            "fps": {"type": "integer", "minimum": 1, "maximum": 60},
            "score": {
                "type": ["object", "null"],
                "description": "配乐槽位。asset 来源为开放素材（release_status=open）；api/local/upload 为用户自选通道，不引导到站外未声明接口。",
                "properties": {
                    "source": {"enum": ["site-library", "local-upload", "byok", "local-engine"]},
                    "asset_id": {"type": ["string", "null"]},
                    "model_slug": {"type": ["string", "null"]},
                    "model_name": {"type": ["string", "null"]},
                    "preview": {"type": ["string", "null"]},
                    "sha256": {"type": ["string", "null"]},
                    "release_status": {"enum": ["open", "pending_review", "local", "byok"]},
                    "license": {"type": ["object", "null"]},
                    "start_s": {"type": "number", "minimum": 0},
                    "trim_duration_s": {"type": ["number", "null"], "minimum": 1},
                    "volume": {"type": "number", "minimum": 0, "maximum": 2},
                    "is_preview_excerpt": {"type": "boolean"},
                },
            },
            "visual": {
                "type": ["object", "null"],
                "properties": {
                    "kind": {"enum": ["video", "image", "template"]},
                    "src": {"type": ["string", "null"]},
                    "sha256": {"type": ["string", "null"]},
                    "muted": {"type": "boolean"},
                    "loop": {"type": "boolean"},
                    "fit": {"enum": ["cover", "contain"]},
                    "local_name": {"type": ["string", "null"]},
                },
            },
            "shots": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["index", "start_s", "duration_s"],
                    "properties": {
                        "index": {"type": "integer", "minimum": 1},
                        "start_s": {"type": "number", "minimum": 0},
                        "duration_s": {"type": "number", "minimum": 0.5},
                        "title": {"type": "string"},
                        "scene": {"type": "string"},
                        "transition": {"enum": ["cut", "fade"]},
                        "subtitle_position": {"enum": ["top", "center", "bottom"]},
                    },
                },
            },
            "subtitles": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["start_s", "end_s", "text"],
                    "properties": {
                        "start_s": {"type": "number", "minimum": 0},
                        "end_s": {"type": "number", "minimum": 0},
                        "text": {"type": "string"},
                        "role": {"enum": ["title", "caption", "caption_en", "lyric"]},
                        "position": {"enum": ["top", "center", "bottom"]},
                    },
                },
            },
            "subtitle_style": {
                "type": "object",
                "properties": {
                    "font": {"type": "string"},
                    "size": {"type": "number", "minimum": 12, "maximum": 120},
                    "color": {"type": "string"},
                    "stroke": {"type": "string"},
                    "position": {"enum": ["top", "center", "bottom"]},
                    "bg": {"type": "string"},
                },
            },
            "cover": {"type": ["object", "null"]},
            "export": {
                "type": "object",
                "properties": {
                    "format": {"enum": ["mp4", "webm"]},
                    "width": {"type": "integer", "minimum": 320, "maximum": 1920},
                    "height": {"type": "integer", "minimum": 180, "maximum": 1920},
                    "fps": {"type": "integer", "minimum": 1, "maximum": 30},
                    "video_bitrate": {"type": "string"},
                    "audio_bitrate": {"type": "string"},
                    "include_provenance": {"type": "boolean"},
                },
            },
            "model_slots": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["slot", "channel"],
                    "properties": {
                        "slot": {"type": "string"},
                        "role": {"type": "string"},
                        "channel": {"enum": ["asset", "api", "local", "builtin"]},
                        "name": {"type": "string"},
                        "model_slug": {"type": ["string", "null"]},
                        "asset_id": {"type": ["string", "null"]},
                        "license": {"type": ["string", "null"]},
                        "base_url": {"type": ["string", "null"]},
                        "model": {"type": ["string", "null"]},
                    },
                },
            },
            "usage_log": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "at": {"type": "string"}, "channel": {"type": "string"},
                        "action": {"type": "string"}, "model": {"type": "string"},
                        "note": {"type": "string"}, "status": {"type": "string"},
                    },
                },
            },
            "provenance": {
                "type": "object",
                "required": ["ai_disclosure", "template", "llm"],
                "properties": {
                    "ai_disclosure": {"type": "string"},
                    "template": {"type": "string"},
                    "llm": {"type": ["object", "string", "null"]},
                    "source_batch": {"type": "string"},
                    "license_card": {"type": "string"},
                    "export_result": {"type": ["object", "null"]},
                },
            },
            "notes": {"type": "string"},
        },
    }


def build_demo_projects(data_dir: Path, idx, mvs, lib, pipelines):
    theme_by_id = {t["id"]: t for t in idx.get("themes", [])}
    mv_by_id = {m["theme_id"]: m for m in mvs.get("mvs", [])}
    asset_by_id = {a["asset_id"]: a for a in lib.get("assets", [])}
    pipeline_by_id = {p["id"]: p for p in pipelines["pipelines"]}
    special = {"1-01": "vocal-pop-48s", "4-01": "vocal-folk-48s",
               "17-01": "kids-animation-48s", "18-01": "commercial-hook-28s"}
    defaults = {"font": "Noto Serif SC", "size": 44, "color": "#ffffff", "stroke": "#1b1418",
                "position": "bottom", "bg": "rgba(20,12,16,0.46)"}
    projects = []
    for tid in sorted(mv_by_id):
        mv = mv_by_id[tid]
        theme = load(data_dir / "themes" / f"{tid}.json")
        pipeline_id = special.get(tid) or ("instrumental-theme-48s" if not theme.get("vocal") else "vocal-pop-48s")
        pipe = pipeline_by_id[pipeline_id]
        pub = theme.get("public_best_pick") or {}
        slug = pub.get("model_slug") or theme.get("public_best_pick_slug")
        asset_id = f"{tid}__{slug}"
        asset = asset_by_id.get(asset_id, {})
        preview = asset.get("preview") or f"assets/studio/previews/{tid}/{slug}.mp3"
        pv_file = data_dir.parent / preview
        pv_sha = hashlib.sha256(pv_file.read_bytes()).hexdigest() if pv_file.is_file() else None
        scenes = (theme.get("mv_direction") or {}).get("scenes") or []
        title = theme.get("title", tid)
        model_name = asset.get("model_name") or pub.get("model_name", "")
        lic = asset.get("license") or {}
        visual_ok = mv.get("release_status") == "open" and (data_dir.parent / mv.get("preview", "")).is_file()
        scene_pick = [scenes[0] if scenes else "开场氛围", scenes[len(scenes) // 2] if scenes else "主场景", scenes[-1] if scenes else "收束镜头"]
        shots = []
        for i in range(3):
            shots.append({
                "index": i + 1, "start_s": float(i * 5), "duration_s": 5.0,
                "title": ["开场", "展开", "收束"][i],
                "scene": scene_pick[i],
                "transition": "fade" if i else "cut",
                "subtitle_position": "bottom",
            })
        subtitles = [
            {"start_s": 0.3, "end_s": 4.5, "text": title, "role": "title", "position": "bottom"},
            {"start_s": 5.3, "end_s": 9.5, "text": f"AI 生成音乐 · {model_name}", "role": "caption", "position": "bottom"},
            {"start_s": 10.2, "end_s": 14.5, "text": "示范工程 · 替换素材与字幕后再导出", "role": "caption", "position": "bottom"},
        ]
        model_slots = [
            {"slot": "score", "role": "配乐", "channel": "asset", "name": model_name, "model_slug": slug,
             "asset_id": asset_id, "license": lic.get("name", "")},
            {"slot": "visual", "role": "画面", "channel": "asset",
             "name": "MV 预告（15 秒，静音循环）" if visual_ok else "模板背景（无开放 MV 文件）",
             "asset_id": f"mv-preview-{tid}" if visual_ok else None,
             "license": "CC BY 4.0（本站示范工程）"},
            {"slot": "lyric-asr", "role": "歌词门禁（制作端）", "channel": "builtin",
             "name": "faster-whisper-small", "model_slug": "faster-whisper-small", "asset_id": None,
             "license": "MIT"},
        ]
        project = {
            "schema": "midicn.studio.project/v1",
            "project_version": 1,
            "id": f"demo-{tid}",
            "name": f"{title} · 工作台示例",
            "created_at": NOW_ISO(),
            "updated_at": NOW_ISO(),
            "pipeline_id": pipeline_id,
            "pipeline_version": pipe.get("version", "1.0.0"),
            "theme": {
                "theme_id": tid, "title": title, "title_en": theme.get("title_en") or "",
                "category_slug": theme.get("category_slug", ""),
                "category_name": theme.get("category_name", ""),
                "category_name_en": theme.get("category_name_en", ""),
                "vocal": theme.get("vocal"), "bpm": theme.get("bpm"),
                "keyscale": theme.get("keyscale"),
            },
            "template_id": "shots-3x5",
            "duration_s": 15.0,
            "aspect": "16:9",
            "resolution": {"width": 1280, "height": 720},
            "fps": 24,
            "score": {
                "source": "site-library", "asset_id": asset_id, "model_slug": slug,
                "model_name": model_name, "preview": preview, "sha256": pv_sha,
                "release_status": "open", "license": lic,
                "start_s": 0.0, "trim_duration_s": 15.0, "volume": 1.0,
                "is_preview_excerpt": True,
            },
            "visual": {
                "kind": "video", "src": mv.get("preview"), "muted": True, "loop": True,
                "fit": "cover", "local_name": None, "sha256": None,
            } if visual_ok else {
                "kind": "template", "src": None, "muted": True, "loop": False,
                "fit": "cover", "local_name": None, "sha256": None,
            },
            "shots": shots,
            "subtitles": subtitles,
            "subtitle_style": defaults,
            "cover": None,
            "export": {
                "format": "mp4", "width": 1280, "height": 720, "fps": 24,
                "video_bitrate": "4 Mbps", "audio_bitrate": "128 kbps",
                "include_provenance": True,
            },
            "model_slots": model_slots,
            "usage_log": [],
            "provenance": {
                "ai_disclosure": "AI 生成：配乐与示范 MV 画面来自 batch-01 本地模型；本示例用于演示工作台装配流程。",
                "template": "demo:batch-01",
                "llm": None,
                "source_batch": "batch-01",
                "license_card": "license.html",
            },
            "notes": "示范工程：配乐为 25 秒站点预览片段（截取前 15 秒用于示例），画面为 15 秒 MV 预告（静音循环）；字幕是本示例的模板文案，不是原 MV 的歌词逐句同步。请替换素材与字幕后导出你的版本。",
        }
        if not visual_ok:
            project["notes"] += " 该主题的 MV 配乐来自 pending_review 曲目，MV 预告未用作示例画面，改用模板背景。"
        projects.append(project)
    return {
        "schema": "midicn.studio.demo-projects/v1",
        "generated_at": NOW_ISO(),
        "count": len(projects),
        "note": "由 batch-01 已发布主题的 public_best_pick 生成；15 秒 3 镜示例，示范装配而非原 MV 同步成片。",
        "projects": projects,
    }


def validate_generated(data_dir: Path, pipelines, schema, demos, errors):
    import re
    legacy = re.compile(r"(?<![A-Za-z0-9_])M[1-4](?![A-Za-z0-9])")
    for name in ("pipelines.json", "project-schema.json", "demo-projects.json"):
        txt = (data_dir / name).read_text(encoding="utf-8")
        if legacy.search(txt):
            errors.append(f"legacy short model code in {name}")
    if pipelines.get("count") != 5 or len(pipelines.get("pipelines", [])) != 5:
        errors.append("pipelines count != 5")
    if demos.get("count") != 10 or len(demos.get("projects", [])) != 10:
        errors.append("demo projects count != 10")
    lib = load(data_dir / "library.json")
    asset_ids = {a["asset_id"] for a in lib["assets"]}
    for p in demos["projects"]:
        sc0 = p.get("score") or {}
        if sc0.get("release_status") != "open":
            errors.append(f"demo {p['id']}: score not open")
        if sc0.get("asset_id") not in asset_ids:
            errors.append(f"demo {p['id']}: score asset missing in library")
        if not sc0.get("preview") or not (data_dir.parent / sc0["preview"]).is_file():
            errors.append(f"demo {p['id']}: preview missing")
        if not sc0.get("sha256"):
            errors.append(f"demo {p['id']}: preview sha256 missing")
        for sh in p["shots"]:
            if sh["duration_s"] < 0.5:
                errors.append(f"demo {p['id']}: invalid shot duration")
        total = sum(s["end_s"] - s["start_s"] for s in p["subtitles"] if s["end_s"] > s["start_s"])
        if total <= 0:
            errors.append(f"demo {p['id']}: no subtitles")
    for p in pipelines["pipelines"]:
        ids = [s["id"] for s in p["steps"]]
        if ids != ["topic-card", "compile-prompts", "generate-music", "master-qa",
                   "compare-best-pick", "mv-production", "package-publish"]:
            errors.append(f"pipeline {p['id']}: unexpected steps {ids}")
        for slot in p["model_slots"]:
            if not slot.get("name"):
                errors.append(f"pipeline {p['id']}: empty model slot name")
    if not schema.get("properties", {}).get("schema", {}).get("const"):
        errors.append("project schema missing const schema")


def generate(data_dir: Path, errors=None):
    errors = [] if errors is None else errors
    data_dir = Path(data_dir)
    lib = load(data_dir / "library.json")
    idx = load(data_dir / "themes_index.json")
    mvs = load(data_dir / "mvs.json")
    registry = load(sc.MODELS_JSON)
    pipelines = build_pipelines(data_dir, lib, registry, idx)
    schema = build_project_schema()
    demos = build_demo_projects(data_dir, idx, mvs, lib, pipelines)
    for name, obj in (("pipelines.json", pipelines), ("project-schema.json", schema),
                      ("demo-projects.json", demos)):
        (data_dir / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    validate_generated(data_dir, pipelines, schema, demos, errors)
    return pipelines, schema, demos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(sc.STUDIO.parents[1] / "ai-music-studio" / "data"))
    args = ap.parse_args()
    errors = []
    generate(Path(args.dest), errors)
    for e in errors:
        print("[workspace-data][FAIL] " + e)
    if errors:
        sys.exit(1)
    print("[workspace-data] OK -> " + args.dest)


if __name__ == "__main__":
    main()