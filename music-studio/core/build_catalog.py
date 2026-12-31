# -*- coding: utf-8 -*-
"""
build_catalog.py — S6 素材/教学打包 + catalog.json + site-data schema v2 + exports。

输出：
  themes/<slug>/<tid>/asset/<model-slug>.md        素材卡（含许可摘要与试听/下载路径）
  themes/<slug>/<tid>/asset/license-card.md        该主题全部曲目的许可卡
  themes/<slug>/<tid>/tutorial/README.md + workflow_<model-slug>.json  复现教程
  exports/music/<tid>/<model-slug>/music_320k.mp3  仅 release_status=open 的曲目进入可下载导出目录
  catalog.json                                     全站唯一数据源（schema v2）
  site-data/{home,library,tutorials,mvs,themes_index}.json
  site-data/themes/<tid>.json                      220 个主题详情（未发布主题为 planned 占位）
用法：python build_catalog.py [--batch batch-01]
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from studio_common import STUDIO, load_json, save_json, now_iso, resolve_model_slug

SITE_DATA_SCHEMA = "music-studio-site-data/v2"
CATALOG_SCHEMA = "music-studio-catalog/v2"
SLUG_ACE_STEP = "ace-step-1-5-xl-turbo"
SLUG_MINIMAX = "minimax-music-3"
SLUG_ACE_MUSIC = "ace-music-v1-flash"
SLUG_STABLE_AUDIO = "stable-audio-3-medium-base"

NODE_HINT = {
    SLUG_ACE_STEP: "UNETLoader(acestep_v1.5_xl_turbo_bf16) + DualCLIPLoader(qwen_0.6b/4b_ace15) + TextEncodeAceStepAudio1.5 → KSampler(8 步 euler/simple cfg1) → VAEDecodeAudio",
    SLUG_MINIMAX: "UNETLoader(minimax_music3_dit_int8_convrot) + CLIPLoader(minimax_music3_text_encoder_pruned_int8_convrot) + MiniMaxMusic3TextEncode + EmptyMiniMaxMusic3LatentAudio → KSampler(30 步 euler/simple cfg1.7) → VAEDecodeAudioTiled",
    SLUG_ACE_MUSIC: "CheckpointLoaderSimple(ace_music_v1_flash_int8_convrot) + TextEncodeAceMusicFlash(plan_mode=use supplied plan) + EmptyAceMusicFlashLatentAudio → SampleAceMusicFlash(sampler=ab3, 15 步) → VAEDecodeAudio",
    SLUG_STABLE_AUDIO: "CheckpointLoaderSimple(stable_audio_3_medium_base) + CLIPLoader(t5gemma_b_b_ul2, type=stable_audio) + EmptyLatentAudio → KSampler(50 步 lcm/simple cfg7) → VAEDecodeAudio",
}


def rel(p, root):
    try:
        return str(Path(p).relative_to(root)).replace("\\", "/")
    except Exception:
        return str(p)


def _pick_from_track(track):
    if not track:
        return None
    return {
        "model_slug": track["model_slug"],
        "model_name": track.get("model_name"),
        "total": track.get("total"),
        "dimensions": track.get("dimensions"),
        "release_status": track.get("release_status"),
        "reason": None,
        "audio": {
            "master_wav": track["files"]["master_wav"],
            "mp3": track["files"]["mp3"],
            "raw_flac": track["files"]["raw_flac"],
        },
    }


def _public_best(best_json, tracks, theme_models):
    """公开首选：只在 open、QA 通过且未 rejected 的曲目中按总分取最高；缺失时按主题模型顺序稳定决胜。"""
    if best_json and isinstance(best_json.get("public_best_pick"), dict):
        return best_json["public_best_pick"]
    if best_json and (best_json.get("lyric_check") or {}).get("enabled"):
        # 人声主题已启用歌词完整度门禁：没有合格的公开首选时宁缺毋滥，不回退到未过门禁的曲目
        return None
    by_slug = {t["model_slug"]: t for t in tracks}
    candidates = []
    for slug in theme_models:
        t = by_slug.get(slug)
        if not t or t.get("release_status") != "open" or t.get("qa_status") != "pass" or t.get("rejected"):
            continue
        if t.get("total") is None:
            continue
        candidates.append(t)
    if not candidates:
        return None
    candidates.sort(key=lambda t: t["total"], reverse=True)
    pick = _pick_from_track(candidates[0])
    if pick:
        pick["reason"] = "公开首选（仅在 release_status=open 的合格曲目中排序）"
    return pick


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    args = ap.parse_args()

    batch_id = args.batch
    release_tag = f"studio-{batch_id}"
    bundle_open = f"studio-{batch_id}-open-mp3.zip"
    bundle_mv = f"studio-{batch_id}-mv.zip"
    batch_num = int(batch_id.split("-")[1])
    plan = load_json(STUDIO / "batches" / batch_id / "plan.json") or {}
    plan_themes = plan.get("themes") or plan.get("theme_ids") or []
    taxonomy = load_json(STUDIO / "taxonomy" / "themes.json")
    categories = load_json(STUDIO / "taxonomy" / "categories.json")
    vocab = load_json(STUDIO / "taxonomy" / "tag-vocabulary.json")
    registry = load_json(STUDIO / "models" / "model-registry.json")

    cat_list = categories["categories"] if isinstance(categories, dict) and "categories" in categories else categories
    themes_list = taxonomy["themes"] if isinstance(taxonomy, dict) and "themes" in taxonomy else taxonomy
    model_by_slug = {m["id"]: m for m in registry["models"]}
    model_order = [m["id"] for m in registry["models"]]
    cat_by_id = {c.get("id"): c for c in cat_list}

    assets = []
    mv_list = []
    tutorial_list = []
    theme_details = []
    published_themes = 0
    index_rows = []

    sd = STUDIO / "site-data"
    (sd / "themes").mkdir(parents=True, exist_ok=True)

    for t in themes_list:
        tid = t["id"]
        cat_slug = t["category_slug"]
        tdir = STUDIO / "themes" / cat_slug / tid
        theme_json = load_json(tdir / "theme.json")
        in_batch = tid in plan_themes and bool(theme_json)
        cat = cat_by_id.get(t.get("category_id"), {})
        title = (theme_json or {}).get("title") or t.get("title") or t.get("name")
        title_en = (theme_json or {}).get("title_en") or t.get("title_en") or ""
        base_tags = (theme_json or {}).get("tags") or t.get("tags") or {}
        models_slugs = [resolve_model_slug(m) for m in ((theme_json or {}).get("models") or t.get("models") or [])]

        if in_batch:
            published_themes += 1
            review = load_json(tdir / "review" / "compare.json") or {}
            best = load_json(tdir / "review" / "best-pick.json") or {}
            best_model = resolve_model_slug(best.get("best_model") or best.get("model_slug")) if (best.get("best_model") or best.get("model_slug")) else None
            tracks = []
            asset_dir = tdir / "asset"; asset_dir.mkdir(exist_ok=True)
            tut_dir = tdir / "tutorial"; tut_dir.mkdir(exist_ok=True)
            lic_lines = [f"# 许可卡 · {tid} {title}", "",
                         "统一口径：**模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权**；不写“绝对无版权风险”。", ""]
            for mid in models_slugs:
                mdir = tdir / "models" / mid
                rec = load_json(mdir / "recipe.json")
                if not rec:
                    continue
                lic = rec.get("license_snapshot", {})
                model = model_by_slug.get(mid, {})
                rv = review.get("models", {}).get(mid, {})
                qa_status = rec.get("qa", {}).get("status", "unknown")
                qa_failed = rec.get("qa", {}).get("failed_checks", [])
                release = rec.get("release_status", "open")
                is_best = (mid == best_model)
                export_mp3 = None
                if release == "open" and qa_status == "pass":
                    edir = STUDIO / "exports" / "music" / tid / mid
                    edir.mkdir(parents=True, exist_ok=True)
                    src_mp3 = mdir / "music_320k.mp3"
                    dst_mp3 = edir / "music_320k.mp3"
                    if src_mp3.exists():
                        shutil.copy2(src_mp3, dst_mp3)
                        export_mp3 = rel(dst_mp3, STUDIO)
                preview_rel = f"assets/studio/previews/{tid}/{mid}.mp3"
                preview = preview_rel if (STUDIO / "previews" / tid / f"{mid}.mp3").exists() else None
                download = None
                if release == "open" and qa_status == "pass":
                    download = {
                        "release": release_tag,
                        "bundle": bundle_open,
                        "path_in_bundle": f"music/{tid}/{mid}/music_320k.mp3",
                        "bytes": (mdir / "music_320k.mp3").stat().st_size if (mdir / "music_320k.mp3").exists() else None,
                    }
                created = rec.get("created") or (theme_json or {}).get("created")
                files = {
                    "master": rel(mdir / "master.wav", STUDIO),
                    "mp3": rel(mdir / "music_320k.mp3", STUDIO),
                    "flac": rel(mdir / "raw.flac", STUDIO),
                    "recipe": rel(mdir / "recipe.json", STUDIO),
                    "workflow": rel(mdir / "workflow.json", STUDIO),
                    "master_wav": rel(mdir / "master.wav", STUDIO),
                    "raw_flac": rel(mdir / "raw.flac", STUDIO),
                }
                track = {
                    "asset_id": f"{tid}__{mid}",
                    "theme_id": tid,
                    "model_id": mid,
                    "model_slug": mid,
                    "model_name": rec.get("model_name") or model.get("name") or mid,
                    "weight_file": rec.get("weight_file"),
                    "seed": rec.get("seed"), "bpm": rec.get("bpm"), "keyscale": rec.get("keyscale"),
                    "duration_requested": rec.get("duration_requested"), "duration_actual": rec.get("duration_actual"),
                    "duration_s": rec.get("duration_actual"),
                    "native_sample_rate": rec.get("native_sample_rate"),
                    "steps": rec.get("steps"), "cfg": rec.get("cfg"), "sampler": rec.get("sampler"),
                    "elapsed_s": rec.get("elapsed_s"), "lufs": rec.get("lufs"), "true_peak": rec.get("true_peak"),
                    "qa_status": qa_status, "qa": {"status": qa_status, "failed_checks": qa_failed},
                    "release_status": release,
                    "rejected": bool(rv.get("rejected", qa_status != "pass")),
                    "is_best_pick": is_best,
                    "lyric": rv.get("lyric"),
                    "dimensions": rv.get("dimensions"), "total": rv.get("total"),
                    "review_notes": rv.get("review_notes", []),
                    "files": files,
                    "asset_card": f"themes/{cat_slug}/{tid}/asset/{mid}.md",
                    "tutorial": f"themes/{cat_slug}/{tid}/tutorial/README.md",
                    "export_mp3": export_mp3,
                    "preview": preview,
                    "download": download,
                    "license": {
                        "name": lic.get("license"), "short": lic.get("short"),
                        "commercial_use": lic.get("commercial_use"), "revenue_threshold": lic.get("revenue_threshold"),
                        "attribution": lic.get("attribution"), "source_url": lic.get("source_url"),
                    },
                    "ai_generated": rec.get("ai_generated", True),
                    "created": created,
                }
                tracks.append(track)
                assets.append({
                    **track,
                    "title": title, "title_en": title_en, "category_slug": cat_slug,
                    "category_name": (theme_json or {}).get("category_name") or cat.get("name"),
                    "category_name_en": cat.get("name_en"),
                    "vocal": theme_json["vocal"], "tags": base_tags,
                    "published": True,
                })

                # ---- asset card
                md = [f"# 素材卡 · {tid} {title} · {mid} {rec.get('model_name','')}", "",
                      f"- 主题：{tid} {title}（{cat_slug}）　{'人声' if theme_json['vocal'] else '器乐'}　"
                      f"{theme_json['bpm']} BPM　{theme_json['keyscale']}　目标 {theme_json['duration_requested_s']}s",
                      f"- 模型：**{rec.get('model_name') or model.get('name')}**（slug：`{mid}`）",
                      f"- 时长：{rec.get('duration_actual')}s　原始采样率：{rec.get('native_sample_rate')}Hz　母带：-16 LUFS / 真峰值 {rec.get('true_peak')} dBTP",
                      f"- 发布状态：**{release}**　QA：**{qa_status}**　{'★ 自动首选（参考）' if is_best else ''}",
                      (f"- 歌词检查（本地 ASR）：**{rv.get('lyric', {}).get('lines_matched')}/{rv.get('lyric', {}).get('lines_total')} 行**，"
                       f"{'✓ 完整演唱' if rv.get('lyric', {}).get('gate_pass') else '✗ 未过门禁（缺行 ' + str(rv.get('lyric', {}).get('missing_lines')) + '）'}"
                       if rv.get("lyric") else "- 歌词检查：不适用（器乐主题）"),
                      f"- 许可：{lic.get('license')}（{lic.get('short')}）；商用条件：{lic.get('commercial_use')}；营收门槛：{lic.get('revenue_threshold')}；署名：{lic.get('attribution')}",
                      "", "## 试听 / 下载（仓库内相对主题目录）", "",
                      f"- `models/{mid}/music_320k.mp3`（320kbps MP3，建议试听）",
                      f"- `models/{mid}/master.wav`（48 kHz / 24-bit 母带）",
                      f"- `models/{mid}/raw.flac`（模型原始输出）",
                      f"- `models/{mid}/recipe.json`、`models/{mid}/workflow.json`（生成记录与可复现工作流）",
                      f"- 站内预览：{('`' + preview + '`') if preview else '尚未生成预览片段'}",
                      f"- 公开导出：{('`' + export_mp3 + '`') if export_mp3 else '不进入 exports（release_status=' + release + '）'}",
                      "", f"AI 生成声明：本曲由本地模型 **{rec.get('model_name') or model.get('name')}**（`{mid}`）生成，建议对外标注“AI 生成”。", ""]
                (asset_dir / f"{mid}.md").write_text("\n".join(md), encoding="utf-8")
                lic_lines += [f"## {rec.get('model_name') or model.get('name')} · `{mid}`", "",
                              f"- 发布状态：**{release}**；QA：{qa_status}；AI 生成：是",
                              f"- 许可：{lic.get('license')}",
                              f"- 商用条件：{lic.get('commercial_use')}；营收门槛：{lic.get('revenue_threshold')}",
                              f"- 署名/标注：{lic.get('attribution')}",
                              f"- 许可来源：{lic.get('source_url')}", ""]
                wf = load_json(mdir / "workflow.json")
                if wf:
                    save_json(tut_dir / f"workflow_{mid}.json", wf)
            (asset_dir / "license-card.md").write_text("\n".join(lic_lines), encoding="utf-8")

            # ---- tutorial README
            best_rec = load_json(tdir / "models" / best_model / "recipe.json") if best_model else None
            tl = [f"# 复现教程 · {tid} {title}", "",
                  "## 1. 主题规格", "",
                  f"- BPM {theme_json['bpm']}，调性 {theme_json['keyscale']}，拍号 {theme_json.get('timesignature', '4')}/4，目标时长 {theme_json['duration_requested_s']}s，循环：{'是' if theme_json['loop'] else '否'}",
                  f"- 形态：{'人声（' + theme_json['vocal_type'] + '）' if theme_json['vocal'] else '器乐'}；语言：{theme_json.get('language_name', '')}",
                  f"- 模型池：{', '.join(models_slugs)}",
                  f"- 提示词母版：`prompts/master.md`；各模型入口：`prompts/<model-slug>.txt`（本主题：{', '.join('`prompts/' + m + '.txt`' for m in models_slugs)}）；歌词：`lyrics/lyrics.txt`", "",
                  "## 2. 统一工作流（ComfyUI API）", "",
                  "| 模型 | 关键节点 | 关键参数 | 工作流文件 |", "|---|---|---|---|"]
            for mid in models_slugs:
                rec = load_json(tdir / "models" / mid / "recipe.json") or {}
                mname = rec.get("model_name") or model_by_slug.get(mid, {}).get("name") or mid
                tl.append(f"| {mname}（`{mid}`） | {NODE_HINT.get(mid, '')} | seed={rec.get('seed')} steps={rec.get('steps')} cfg={rec.get('cfg')} sampler={rec.get('sampler')} | `workflow_{mid}.json` |")
            tl += ["", "## 3. 复现步骤（本地）", "",
                   "```powershell",
                   "$py = 'C:\\comfyui\\venv\\Scripts\\python.exe'",
                   "$ms = 'C:\\Users\\lingyan\\Desktop\\midicn\\content\\local-ai-lyrics-song-music-mv-pipeline\\music-studio'",
                   f"& $py \"$ms\\core\\run_theme.py\" --theme {tid} --models {','.join(models_slugs)} --force",
                   f"& $py \"$ms\\core\\review_theme.py\" --theme {tid} --force",
                   "```", "",
                   "1. 确认 ComfyUI 在线（`http://127.0.0.1:8188`），模型文件已按 `models/model-registry.json` 就位。",
                   "2. `run_theme.py` 读取 `prompts/<model-slug>.txt` 与清洗后的歌词构建工作流（见 `core/workflows.py`），提交后保存 `raw.flac`、`workflow.json`、`recipe.json`。",
                   "3. 母带环节统一转 48 kHz 立体声、-16 LUFS、真峰值 ≤ -1 dBTP（`core/studio_common.py::master_audio`），输出 `master.wav` 与 `music_320k.mp3`。",
                   "4. `qa_audio.py` 做客观 QA（解码/采样率/声道/响度/削波/静音/时长），记录在 `recipe.json → qa`。", "",
                   "## 4. 关键参数速查（来自自动首选生成记录）", ""]
            if best_rec:
                tl += [f"- 自动首选（参考）：**{best_rec.get('model_name')}（`{best_model}`）**，seed={best_rec.get('seed')}，steps={best_rec.get('steps')}，cfg={best_rec.get('cfg')}，sampler={best_rec.get('sampler')}",
                       f"- 模型原始采样率：{best_rec.get('native_sample_rate')} Hz（MiniMax Music 3 / Stable Audio 3 Medium Base 实测 44100 Hz，ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 为 48000 Hz；母带阶段统一重采样到 48000 Hz）",
                       f"- `prompt_sent` 原文见 `models/{best_model}/recipe.json`"]
            tl += ["", "## 5. 失败提示 / 排错", "",
                   "- **MiniMax Music 3 / Stable Audio 3 Medium Base 原始 44.1 kHz**：属于模型原生输出，不要误判为 QA 失败；母带阶段统一重采样 48 kHz。",
                   "- **Stable Audio 3 Medium Base 只能用 `stable_audio_3_medium_base.safetensors`**（Base），禁止误用蒸馏版 `stable_audio_3_medium.safetensors`；不参与人声主题。",
                   "- **ACE Music V1 Flash INT8 的 TextEncodeAceMusicFlash** 需要 `use_abc=false, abc='', plan_mode='use supplied plan'` 及 music_* 参数，否则节点报错；其输出默认 `release_status=pending_review`。",
                   "- **ACE-Step 1.5 XL Turbo 人声歌词**：提交前剔除歌词里的括号舞台提示（如 `(蝉鸣与木吉他分解和弦)`），否则可能被当成歌词唱出。",
                   "- **器乐主题**：ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 传空歌词，MiniMax Music 3 传 `[Instrumental]`。",
                   "- **显存**：单卡 24 GB，换模型前调用 ComfyUI `/free` 卸载旧模型，避免 OOM。",
                   "- **时长**：ACE-Step 1.5 XL Turbo / MiniMax Music 3 / ACE Music V1 Flash INT8 对目标时长响应较好；Stable Audio 3 Medium Base 以实际输出为准，QA 按 0.5–1.6 倍目标时长判定。", ""]
            (tut_dir / "README.md").write_text("\n".join(tl), encoding="utf-8")

            public_best = _public_best(best, tracks, models_slugs)
            # ---- MV
            mvq = load_json(tdir / "mv" / "qa.json")
            mvsb = load_json(tdir / "mv" / "storyboard.json")
            mv_obj = None
            if mvq and mvsb:
                audio_model = resolve_model_slug(mvsb["audio"]["model_id"]) if mvsb["audio"].get("model_id") else None
                mv_release = mvsb["audio"].get("release_status")
                mv_obj = {
                    "theme_id": tid, "title": title, "status": mvq.get("status"),
                    "duration_s": mvsb["mv_spec"]["total_s"], "width": 1280, "height": 704, "fps": 24,
                    "audio_model": audio_model, "audio_model_slug": audio_model,
                    "audio_model_name": mvsb["audio"].get("model_name"),
                    "release_status": mv_release,
                    "preview": f"assets/studio/previews/{tid}/mv_teaser_15s.mp4" if (STUDIO / "previews" / tid / "mv_teaser_15s.mp4").exists() else None,
                    "download": ({"release": release_tag, "bundle": bundle_mv, "path_in_bundle": f"mv/{tid}/{tid}_mv.mp4"}
                                 if mv_release == "open" and mvq.get("status") == "pass" else None),
                    "files": {
                        "mp4": rel(tdir / "mv" / "final" / f"{tid}_mv.mp4", STUDIO),
                        "cover": rel(tdir / "mv" / "final" / "cover.jpg", STUDIO),
                        "storyboard_md": rel(tdir / "mv" / "storyboard.md", STUDIO),
                        "storyboard_jpg": rel(tdir / "mv" / "final" / "storyboard.jpg", STUDIO),
                        "license_card": rel(tdir / "mv" / "license-card.md", STUDIO),
                        "qa": rel(tdir / "mv" / "qa.json", STUDIO),
                        "subs": rel(tdir / "mv" / "subs.ass", STUDIO),
                    },
                    "shot_count": len(mvsb["shots"]),
                    "qa_checks": mvq.get("checks"),
                }
                mv_list.append(mv_obj)

            # ---- theme detail page data
            detail = {
                "schema": SITE_DATA_SCHEMA,
                "published": True,
                "status": "published",
                "theme_id": tid, "title": title, "title_en": title_en,
                "category_slug": cat_slug, "category_name": (theme_json or {}).get("category_name") or cat.get("name"),
                "category_name_en": cat.get("name_en"),
                "vocal": theme_json["vocal"], "vocal_type": theme_json["vocal_type"],
                "bpm": theme_json["bpm"], "keyscale": theme_json["keyscale"],
                "duration_requested_s": theme_json["duration_requested_s"], "loop": theme_json["loop"],
                "tags": base_tags, "seven_dim": base_tags,
                "brief": theme_json["brief"], "prompt_master": theme_json["prompt_master"],
                "lyrics": (tdir / "lyrics" / "lyrics.txt").read_text(encoding="utf-8") if (tdir / "lyrics" / "lyrics.txt").exists() else None,
                "mv_direction": theme_json["mv_direction"],
                "tracks": tracks,
                "review": {
                    "method": review.get("method"), "dimension_names": review.get("dimension_names"),
                    "ranking": review.get("ranking"), "rejected_models": review.get("rejected_models"),
                    "best": best.get("best_pick") or review.get("best"),
                    "public_best": public_best or review.get("public_best"),
                    "scores": review.get("scores") or best.get("scores"),
                    "compare_md": f"themes/{cat_slug}/{tid}/review/compare.md",
                },
                "best_pick": best.get("best_pick") or _pick_from_track(next((x for x in tracks if x["model_slug"] == best_model), None)),
                "public_best_pick": public_best,
                "best_pick_slug": best_model,
                "public_best_pick_slug": (public_best or {}).get("model_slug"),
                "mv": mv_obj,
                "links": {
                    "theme_json": f"themes/{cat_slug}/{tid}/theme.json",
                    "compare_md": f"themes/{cat_slug}/{tid}/review/compare.md",
                    "compare_json": f"themes/{cat_slug}/{tid}/review/compare.json",
                    "best_pick": f"themes/{cat_slug}/{tid}/review/best-pick.json",
                    "license_card": f"themes/{cat_slug}/{tid}/asset/license-card.md",
                    "tutorial": f"themes/{cat_slug}/{tid}/tutorial/README.md",
                },
            }
            tutorial_list.append({
                "theme_id": tid, "title": title, "title_en": title_en, "category_slug": cat_slug, "vocal": theme_json["vocal"],
                "models": models_slugs, "best_pick": best_model,
                "public_best_pick": (public_best or {}).get("model_slug"),
                "readme": f"themes/{cat_slug}/{tid}/tutorial/README.md",
                "workflows": {m: f"themes/{cat_slug}/{tid}/tutorial/workflow_{m}.json" for m in models_slugs
                              if (tut_dir / f"workflow_{m}.json").exists()},
                "bpm": theme_json["bpm"], "keyscale": theme_json["keyscale"],
                "duration_requested_s": theme_json["duration_requested_s"], "loop": theme_json["loop"],
                "prompt_master": theme_json["prompt_master"], "seed": theme_json.get("seed"),
            })
            index_scores = {slug: (next((x for x in tracks if x["model_slug"] == slug), {}) or {}).get("total") for slug in models_slugs}
            index_rows.append({
                "id": tid, "title": title, "title_en": title_en,
                "category_slug": cat_slug, "category_name": theme_json.get("category_name") or cat.get("name"),
                "category_name_en": cat.get("name_en"),
                "vocal": theme_json["vocal"], "vocal_type": theme_json["vocal_type"],
                "bpm": theme_json["bpm"], "keyscale": theme_json["keyscale"],
                "duration_requested_s": theme_json["duration_requested_s"], "loop": theme_json["loop"],
                "tags": base_tags, "spec": base_tags.get("spec", {}), "batch": theme_json.get("batch"),
                "published": True, "status": "published", "models": models_slugs,
                "scores": index_scores,
                "best_pick": best_model, "public_best_pick": (public_best or {}).get("model_slug"),
                "track_count": len(tracks),
                "mv": {"status": (mv_obj or {}).get("status"), "release_status": (mv_obj or {}).get("release_status")},
            })
        else:
            planned_detail = {
                "schema": SITE_DATA_SCHEMA, "published": False, "status": "planned",
                "theme_id": tid, "title": title, "title_en": title_en,
                "category_slug": cat_slug, "category_name": t.get("category_name") or cat.get("name"),
                "category_name_en": cat.get("name_en"),
                "vocal": t.get("vocal"), "vocal_type": t.get("vocal_type"),
                "bpm": (base_tags.get("spec") or {}).get("bpm"),
                "keyscale": None,
                "duration_requested_s": (base_tags.get("spec") or {}).get("duration_s"),
                "loop": (base_tags.get("spec") or {}).get("loop") == "可循环",
                "tags": base_tags, "seven_dim": base_tags,
                "brief": None, "prompt_master": None, "lyrics": None, "mv_direction": None,
                "tracks": [], "review": None,
                "best_pick": None, "public_best_pick": None,
                "best_pick_slug": None, "public_best_pick_slug": None, "mv": None, "links": {},
            }
            detail = planned_detail
            index_rows.append({
                "id": tid, "title": title, "title_en": title_en,
                "category_slug": cat_slug, "category_name": t.get("category_name") or cat.get("name"),
                "category_name_en": cat.get("name_en"),
                "vocal": t.get("vocal"), "vocal_type": t.get("vocal_type"),
                "bpm": (base_tags.get("spec") or {}).get("bpm"), "keyscale": None,
                "duration_requested_s": (base_tags.get("spec") or {}).get("duration_s"),
                "loop": (base_tags.get("spec") or {}).get("loop") == "可循环",
                "tags": base_tags, "spec": base_tags.get("spec", {}), "batch": t.get("batch"),
                "published": False, "status": "planned", "models": models_slugs,
                "scores": {}, "best_pick": None, "public_best_pick": None, "track_count": 0,
                "mv": {"status": None, "release_status": None},
            })
        save_json(sd / "themes" / f"{tid}.json", detail)
        theme_details.append(detail)

    # ---- catalog.json
    cat_out = []
    for c in cat_list:
        cid = c.get("id")
        cnt = sum(1 for t in themes_list if t.get("category_id") == cid)
        cat_out.append({**c, "theme_count": cnt,
                        "slug": c.get("slug", c.get("name")), "name_en": c.get("name_en", "")})
    catalog_models = []
    for m in registry["models"]:
        l = m["license"]
        catalog_models.append({
            "id": m["id"], "slug": m["id"], "name": m["name"], "family": m.get("family"),
            "license": l["name"], "short": l["short"], "commercial_use": l["commercial_use"],
            "revenue_threshold": l.get("revenue_threshold"), "attribution": l.get("attribution"),
            "source_url": l.get("source_url"), "conditions": l.get("conditions", []),
            "service_clause": l.get("service_clause"),
            "release_default": m.get("release_status_default", "open"),
            "native_sample_rate": (m.get("capabilities") or {}).get("native_sample_rate"),
            "capabilities": m.get("capabilities"),
            "role": m.get("role", ""),
        })
    catalog = {
        "schema": CATALOG_SCHEMA,
        "generated_at": now_iso(),
        "batch": batch_id,
        "counts": {
            "categories": len(cat_list), "themes_total": len(themes_list),
            "themes_published": published_themes,
            "tracks_total": sum(len(t["tracks"]) for t in theme_details if t.get("published")),
            "tracks_passed": sum(1 for t in theme_details for tr in t.get("tracks", []) if tr["qa_status"] == "pass"),
            "tracks_rejected": sum(1 for t in theme_details for tr in t.get("tracks", []) if tr["rejected"]),
            "tracks_pending_review": sum(1 for t in theme_details for tr in t.get("tracks", []) if tr["release_status"] == "pending_review"),
            "tracks_open": sum(1 for t in theme_details for tr in t.get("tracks", []) if tr["release_status"] == "open" and tr["qa_status"] == "pass"),
            "mvs": len(mv_list), "mvs_passed": sum(1 for m in mv_list if m["status"] == "pass"),
        },
        "release_policy": catalog_release_policy(),
        "release": {"tag": release_tag, "bundles": {"open_mp3": bundle_open, "mv": bundle_mv, "records": f"studio-{batch_id}-records.zip"}},
        "models": catalog_models,
        "categories": cat_out,
        "themes": index_rows,
        "assets": assets,
        "mvs": mv_list,
        "tutorials": tutorial_list,
        "filters": {"tag_vocabulary": vocab},
    }
    save_json(STUDIO / "catalog.json", catalog)

    # ---- site-data v2 root files
    home_counts = dict(catalog["counts"])
    home_counts["assets_total"] = len(assets)
    save_json(sd / "home.json", {
        "schema": SITE_DATA_SCHEMA,
        "generated_at": catalog["generated_at"], "batch": batch_id,
        "counts": home_counts,
        "models": catalog_models,
        "categories": [{"id": c.get("id"), "slug": c.get("slug", c.get("name")), "name": c.get("name"),
                        "name_en": c.get("name_en", ""), "theme_count": c["theme_count"],
                        "vocal_count": c.get("vocal_count"), "instrumental_count": c.get("instrumental_count")} for c in cat_out],
        "batch_themes": [{"id": t["theme_id"], "title": t["title"], "title_en": t.get("title_en", ""),
                          "category_slug": t["category_slug"], "vocal": t["vocal"],
                          "best_pick": t.get("best_pick_slug"), "public_best_pick": t.get("public_best_pick_slug"),
                          "mv": (t["mv"] or {}).get("files", {}).get("mp4")} for t in theme_details if t.get("published")],
        "filters": {"tag_vocabulary": vocab, "dimensions": vocab.get("dimensions", [])},
        "release_policy": catalog["release_policy"],
        "release": catalog["release"],
    })
    save_json(sd / "library.json", {
        "schema": SITE_DATA_SCHEMA, "generated_at": catalog["generated_at"],
        "count": len(assets), "assets": assets,
    })
    save_json(sd / "tutorials.json", {
        "schema": SITE_DATA_SCHEMA, "generated_at": catalog["generated_at"],
        "count": len(tutorial_list), "tutorials": tutorial_list,
    })
    save_json(sd / "mvs.json", {
        "schema": SITE_DATA_SCHEMA, "generated_at": catalog["generated_at"],
        "count": len(mv_list), "mvs": mv_list,
    })
    save_json(sd / "themes_index.json", {
        "schema": SITE_DATA_SCHEMA, "generated_at": catalog["generated_at"],
        "count": len(index_rows), "themes": index_rows,
    })
    # licenses.json（4 模型许可卡 + 署名模板）
    save_json(sd / "licenses.json", {
        "schema": SITE_DATA_SCHEMA, "generated_at": catalog["generated_at"],
        "disclaimer": "模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权；不要写“绝对无版权风险”。",
        "models": [{
            "slug": m["id"], "name": m["name"], "license": m["license"]["name"], "short": m["license"]["short"],
            "commercial_use": m["license"]["commercial_use"], "revenue_threshold": m["license"].get("revenue_threshold"),
            "service_clause": m["license"].get("service_clause"), "attribution": m["license"].get("attribution"),
            "conditions": m["license"].get("conditions", []), "source_url": m["license"].get("source_url"),
            "snapshots": m["license"].get("snapshots", []),
            "release_status_default": m.get("release_status_default", "open"),
            "native_sample_rate": (m.get("capabilities") or {}).get("native_sample_rate"),
        } for m in registry["models"]],
    })

    c = catalog["counts"]
    print(f"[catalog] themes {c['themes_published']}/{c['themes_total']} tracks {c['tracks_total']} "
          f"(pass {c['tracks_passed']}, rejected {c['tracks_rejected']}, pending_review {c['tracks_pending_review']}, open {c['tracks_open']}) "
          f"mvs {c['mvs']} (pass {c['mvs_passed']}); library assets {len(assets)}", flush=True)


def catalog_release_policy():
    return ("ACE-Step 1.5 XL Turbo / MiniMax Music 3：open（4-01 ACE-Step 因歌词门禁未过且开头出现非预期真人署名“词曲 李宗盛”，已挂起为 pending_review 并撤下公开试听/导出）；"
            "Stable Audio 3 Medium Base：仅器乐 open；"
            "ACE Music V1 Flash INT8：输出 pending_review（许可复核挂起，原则可试听/对比/教学，公开下载挂起；batch-01 因许可复核不开放下载）。"
            "对外口径：模型许可允许免费商用（附条件，非全部 OSI 开源）+ 建议标注 AI 生成 + 不保证独占版权。")


if __name__ == "__main__":
    main()