# -*- coding: utf-8 -*-
"""
build_downloads.py — 生成 batch 的 Release 资产包（本地）与 downloads.json 清单。

输出：
  music-studio/releases/<release_tag>/studio-<batch>-open-mp3.zip
  music-studio/releases/<release_tag>/studio-<batch>-mv.zip
  music-studio/releases/<release_tag>/studio-<batch>-records.zip
  music-studio/releases/<release_tag>/*.sha256
  music-studio/site-data/downloads.json
说明：脚本只在本地打包与生成清单（uploaded=false），不执行 GitHub 上传；上传 Release 需用户确认后另行执行。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

RELEASE_REPO = "midicn/ai-music-studio"
RELEASE_BASE = f"https://github.com/{RELEASE_REPO}/releases/download/"


def sha256_file(p: Path, chunk=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def zip_add(zf: zipfile.ZipFile, arcname: str, src: Path, compress_type=zipfile.ZIP_DEFLATED):
    if not src.exists():
        raise FileNotFoundError(src)
    zf.write(src, arcname, compress_type=compress_type)


def build_open_mp3_zip(out: Path, batch_id: str, catalog: dict, registry: dict):
    assets = [a for a in catalog["assets"] if a.get("release_status") == "open" and a.get("qa_status") == "pass"]
    if not assets:
        raise RuntimeError("no open assets for batch " + batch_id)
    manifest = {"release": f"studio-{batch_id}", "batch": batch_id, "generated_at": sc.now_iso(),
                "count": len(assets), "files": []}
    credits = [f"# Credits — studio-{batch_id} open MP3 pack", "",
               "统一声明：模型许可允许免费商用（附条件）；建议标注 AI 生成；不保证独占版权。", ""]
    models_used = sorted({a["model_slug"] for a in assets})
    lic_payload = {"generated_at": sc.now_iso(), "note": "以下为模型许可快照摘要；完整条件与原文见 music-studio/models/。",
                   "models": []}
    for m in registry["models"]:
        if m["id"] in models_used:
            lic_payload["models"].append({
                "slug": m["id"], "name": m["name"], "license": m["license"]["name"],
                "short": m["license"]["short"], "commercial_use": m["license"]["commercial_use"],
                "revenue_threshold": m["license"].get("revenue_threshold"),
                "service_clause": m["license"].get("service_clause"),
                "attribution": m["license"].get("attribution"),
                "conditions": m["license"].get("conditions", []),
                "source_url": m["license"].get("source_url"),
            })
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for a in assets:
            mp3 = sc.STUDIO / a["files"]["mp3"]
            arc = f"music/{a['theme_id']}/{a['model_slug']}/music_320k.mp3"
            zip_add(zf, arc, mp3, compress_type=zipfile.ZIP_STORED)
            manifest["files"].append({
                "path": arc, "bytes": mp3.stat().st_size, "sha256": sha256_file(mp3),
                "asset_id": a["asset_id"], "theme_id": a["theme_id"], "title": a.get("title"),
                "model_slug": a["model_slug"], "model_name": a["model_name"],
                "duration_s": a.get("duration_actual"), "lufs": a.get("lufs"), "true_peak": a.get("true_peak"),
                "license": a.get("license", {}).get("name"), "release_status": a.get("release_status"),
            })
            credits += [f"## {a['theme_id']} {a.get('title','')} — {a['model_name']} (`{a['model_slug']}`)", "",
                        f"- 文件：`{arc}`",
                        f"- 许可：{a.get('license', {}).get('name')}；AI 生成；建议标注 “AI 生成”。",
                        f"- 署名/标注：{a.get('license', {}).get('attribution')}", ""]
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        zf.writestr("LICENSE.json", json.dumps(lic_payload, ensure_ascii=False, indent=2))
        zf.writestr("CREDITS.md", "\n".join(credits) + "\n")
    return {"file": out.name, "bytes": out.stat().st_size, "sha256": sha256_file(out),
            "contains": manifest["files"], "count": len(assets)}


def build_mv_zip(out: Path, catalog: dict, registry: dict):
    mvs = [m for m in catalog.get("mvs", []) if m.get("release_status") == "open" and m.get("status") == "pass"]
    manifest = {"generated_at": sc.now_iso(), "count": len(mvs), "files": []}
    visual_reg = sc.load_json(sc.STUDIO / "models" / "visual-tools-registry.json") or {}
    audio_used = sorted({(m.get("audio_model_slug") or m.get("audio_model")) for m in mvs})
    lic_payload = {
        "generated_at": sc.now_iso(),
        "note": "本包仅含 AI 生成 MV 成片与封面，不含模型权重。许可为摘要，完整条件与原文快照见 music-studio/models/。",
        "audio_models": [],
        "visual_models": visual_reg.get("visual_models", []),
        "tools_and_assets": visual_reg.get("tools_and_assets", []),
    }
    for m in registry["models"]:
        if m["id"] in audio_used:
            lic_payload["audio_models"].append({
                "slug": m["id"], "name": m["name"], "license": m["license"]["name"],
                "short": m["license"]["short"], "commercial_use": m["license"]["commercial_use"],
                "revenue_threshold": m["license"].get("revenue_threshold"),
                "service_clause": m["license"].get("service_clause"),
                "attribution": m["license"].get("attribution"),
                "conditions": m["license"].get("conditions", []),
                "source_url": m["license"].get("source_url"),
                "snapshots": m["license"].get("snapshots", []),
            })
    credits = [
        f"# Credits — studio-batch-01 MV pack ({len(mvs)} open MVs)", "",
        "统一声明：AI 生成内容；模型许可允许免费商用（附条件）；不保证独占版权，也不保证“零法律风险”。",
        "本包不包含模型权重；完整许可快照与逐主题 license-card.md 见 records 包。", "",
        "## 画面与工具（全包通用）", "",
        "- 关键帧：Z-Image Turbo（Apache-2.0，Tongyi-MAI / Comfy-Org 打包）；Z-Image 文本编码器与 Autoencoder 同样遵循 Apache-2.0。",
        "- 视频：LTX-2.5 22B distilled NVFP4（LTX-2.x Community License）：年营收低于 1000 万美元的实体可免费商用/生产使用；达到或超过 1000 万美元需付费商业许可；不得移除/绕过法规要求的 AI 透明度/水印/内容凭证；输出由使用者自行负责。",
        "- 字幕合成：FFmpeg 9.0.2（本地工具，GPLv3 构建，不随包分发二进制；工具许可不改变成片归属）；字幕字体 Noto Serif SC / Noto Sans SC（SIL OFL 1.1，随包仅含渲染后的画面，不含字体文件）。",
        "- 网页导出工具：mp4-muxer 5.2.2（MIT，仅工作台使用，不随成片包分发）。", "",
        "## 逐支 MV", "",
    ]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for m in mvs:
            mp4 = sc.STUDIO / m["files"]["mp4"]
            arc = f"mv/{m['theme_id']}/{m['theme_id']}_mv.mp4"
            zip_add(zf, arc, mp4, compress_type=zipfile.ZIP_STORED)
            manifest["files"].append({
                "path": arc, "kind": "video", "bytes": mp4.stat().st_size, "sha256": sha256_file(mp4),
                "theme_id": m["theme_id"], "title": m.get("title"), "duration_s": m.get("duration_s"),
                "audio_model_slug": m.get("audio_model_slug") or m.get("audio_model"),
                "audio_model_name": m.get("audio_model_name"), "release_status": m.get("release_status"),
            })
            cover = sc.STUDIO / m["files"]["cover"]
            if cover.exists():
                carc = f"mv/{m['theme_id']}/cover.jpg"
                zip_add(zf, carc, cover, compress_type=zipfile.ZIP_STORED)
                manifest["files"].append({
                    "path": carc, "kind": "cover", "bytes": cover.stat().st_size, "sha256": sha256_file(cover),
                    "theme_id": m["theme_id"], "title": m.get("title"),
                })
            credits += [
                f"### {m['theme_id']} {m.get('title', '')}", "",
                f"- 成片：`{arc}`",
                f"- 配乐模型：{m.get('audio_model_name') or m.get('audio_model')}（`{m.get('audio_model_slug') or m.get('audio_model')}`）；AI 生成。",
                f"- 画面：Z-Image Turbo 关键帧 + LTX-2.5 22B distilled NVFP4 图生视频；AI 生成。",
                f"- 逐主题许可卡：`themes/**/{m['theme_id']}/mv/license-card.md`（位于 records 包）。", "",
            ]
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        zf.writestr("LICENSE.json", json.dumps(lic_payload, ensure_ascii=False, indent=2))
        zf.writestr("CREDITS.md", "\n".join(credits) + "\n")
    mp4_files = [x for x in manifest["files"] if x.get("kind") == "video"]
    return {"file": out.name, "bytes": out.stat().st_size, "sha256": sha256_file(out),
            "contains": mp4_files, "count": len(mvs)}


def build_records_zip(out: Path, batch_id: str, catalog: dict):
    plan = sc.load_json(sc.STUDIO / "batches" / batch_id / "plan.json") or {}
    plan_themes = plan.get("themes") or plan.get("theme_ids") or []
    tax = sc.load_json(sc.STUDIO / "taxonomy" / "themes.json") or {}
    by_id = {t["id"]: t for t in tax.get("themes", [])}
    include_names = {"theme.json", "recipe.json", "workflow.json", "compare.json", "compare.md", "best-pick.json",
                     "license-card.md", "README.md", "master.md", "lyrics.txt", "storyboard.json", "storyboard.md",
                     "subs.ass", "qa.json", "lyric-check.json", "keyframes.jsonl", "shots.jsonl"}
    files = []
    for tid in plan_themes:
        t = by_id.get(tid)
        if not t:
            continue
        tdir = sc.STUDIO / "themes" / t["category_slug"] / tid
        for p in sorted(tdir.rglob("*")):
            if not p.is_file():
                continue
            extra = (
                (p.parent.name == "asset" and p.suffix == ".md")
                or (p.parent.name == "prompts" and p.suffix == ".txt")
                or (p.parent.name == "tutorial" and p.name.startswith("workflow_") and p.suffix == ".json")
                or (p.parent.name == "workflows" and p.parent.parent.name == "records" and p.suffix == ".json")
            )
            if p.name not in include_names and not extra:
                continue
            if p.suffix.lower() in {".wav", ".flac", ".mp3", ".mp4", ".jpg", ".jpeg", ".png"}:
                continue
            files.append((f"themes/{t['category_slug']}/{tid}/{p.relative_to(tdir).as_posix()}", p, "zipfile.ZIP_DEFLATED"))
    meta = [
        sc.STUDIO / "catalog.json", sc.STUDIO / "taxonomy" / "themes.json", sc.STUDIO / "taxonomy" / "categories.json",
        sc.STUDIO / "taxonomy" / "tag-vocabulary.json", sc.STUDIO / "models" / "model-registry.json",
        sc.STUDIO / "models" / "model-id-map.json", sc.STUDIO / "models" / "license-matrix.md",
        sc.STUDIO / "models" / "visual-tools-registry.json",
        sc.STUDIO / "batches" / batch_id / "plan.json", sc.STUDIO / "batches" / batch_id / "summary.json",
        sc.STUDIO / "batches" / batch_id / "验收报告.md",
        sc.STUDIO / "batches" / batch_id / "provenance-ledger.json",
        sc.STUDIO / "batches" / batch_id / "生成台账审计报告.md",
        sc.STUDIO / "batches" / batch_id / "logs" / "README.md",
        sc.STUDIO / "feedback" / "ledger.jsonl", sc.STUDIO / "feedback" / "README.md",
    ]
    # 许可快照与字体许可原文：随记录包提供，便于第三方核对模型/工具许可
    for lic_dir in (sc.STUDIO / "models" / "licenses", sc.STUDIO / "core" / "fonts"):
        if lic_dir.exists():
            for p in sorted(lic_dir.glob("*")):
                if p.is_file() and (p.suffix.lower() in {".txt", ".json", ".md"} or p.name.endswith("_NOTICE")):
                    meta.append(p)
    # 初始轮次日志原样保留在 logs/ 下（不伪装成当前重跑日志；说明见 logs/README.md）
    logs_dir = sc.STUDIO / "batches" / batch_id / "logs"
    if logs_dir.exists():
        for p in sorted(logs_dir.glob("*.log")):
            meta.append(p)
    manifest_files = []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arc, p, _ in files:
            zip_add(zf, arc, p)
            manifest_files.append({"path": arc, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
        for p in meta:
            if not p.exists() or not p.is_file():
                continue
            rel = p.relative_to(sc.STUDIO).as_posix()
            if rel.startswith("models/licenses/") or rel.startswith("core/fonts/"):
                arc = "meta/" + rel
            elif rel.startswith(f"batches/{batch_id}/logs/"):
                arc = "meta/" + rel
            else:
                arc = "meta/" + rel
            zip_add(zf, arc, p)
            manifest_files.append({"path": arc, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
        zf.writestr("manifest.json", json.dumps({
            "schema": "music-studio-records/v2",
            "batch": batch_id, "generated_at": sc.now_iso(), "count": len(manifest_files),
            "hash_algorithm": "sha256",
            "note": "包含当前 recipe/workflow/QA/ASR/逐镜记录/许可原文快照与初始轮次日志；初始轮次日志与最终重跑稿存在差异，详见 meta/batches/batch-01/logs/README.md 与 provenance-ledger.json。",
            "files": manifest_files,
        }, ensure_ascii=False, indent=2))
    return {"file": out.name, "bytes": out.stat().st_size, "sha256": sha256_file(out),
            "contains_count": len(manifest_files), "contains": [x["path"] for x in manifest_files]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    args = ap.parse_args()
    batch_id = args.batch
    release_tag = f"studio-{batch_id}"
    catalog = sc.load_json(sc.STUDIO / "catalog.json")
    registry = sc.load_json(sc.STUDIO / "models" / "model-registry.json")
    if not catalog:
        raise SystemExit("catalog.json missing; run build_catalog.py first")
    rel_dir = sc.STUDIO / "releases" / release_tag
    rel_dir.mkdir(parents=True, exist_ok=True)
    base = RELEASE_BASE + release_tag + "/"

    open_name = f"studio-{batch_id}-open-mp3.zip"
    mv_name = f"studio-{batch_id}-mv.zip"
    rec_name = f"studio-{batch_id}-records.zip"

    files = {}
    info = build_open_mp3_zip(rel_dir / open_name, batch_id, catalog, registry)
    files[open_name] = {**info, "url": base + open_name, "release": release_tag,
                        "license": "各曲目模型许可（见 LICENSE.json / CREDITS.md）", "local_path": f"releases/{release_tag}/{open_name}"}
    info = build_mv_zip(rel_dir / mv_name, catalog, registry)
    files[mv_name] = {**info, "url": base + mv_name, "release": release_tag,
                      "license": "AI 生成 MV；随包 LICENSE.json / CREDITS.md 列明音频、画面、字体与工具许可摘要", "local_path": f"releases/{release_tag}/{mv_name}"}
    info = build_records_zip(rel_dir / rec_name, batch_id, catalog)
    files[rec_name] = {**info, "url": base + rec_name, "release": release_tag,
                       "license": "文本与记录包（公开）；仅含 open 与 pending 记录元数据，不含 pending 音频", "local_path": f"releases/{release_tag}/{rec_name}"}
    for name, info in files.items():
        p = rel_dir / name
        sha_p = rel_dir / (name + ".sha256")
        sha_p.write_text(f"{info['sha256']}  {name}\n", encoding="utf-8")
        info["sha256_file"] = f"releases/{release_tag}/{name}.sha256"
    payload = {
        "schema": "music-studio-downloads/v1",
        "generated_at": sc.now_iso(),
        "release_repo": RELEASE_REPO,
        "release_tag": release_tag,
        "base": base,
        "uploaded": False,
        "status": "packaged_local_pending_upload",
        "note": "资产包已在本地生成并计算 SHA-256；尚未上传 GitHub Release。上传并确认 URL 200 后再把 uploaded 置 true。",
        "files": files,
    }
    sc.save_json(sc.STUDIO / "site-data" / "downloads.json", payload)
    for name, info in files.items():
        print(f"[downloads] {name}: {info['bytes']/1024/1024:.1f} MB sha256={info['sha256'][:16]} items={info.get('count', info.get('contains_count'))}", flush=True)
    print(f"[downloads] wrote {sc.STUDIO / 'site-data' / 'downloads.json'}; uploaded=false", flush=True)


if __name__ == "__main__":
    main()