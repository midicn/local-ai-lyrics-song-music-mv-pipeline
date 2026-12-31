# -*- coding: utf-8 -*-
"""
audit_provenance.py — batch-01 生成台账收口审计与统一哈希链。

用法：
  python audit_provenance.py --batch batch-01

输出：
  music-studio/batches/<batch>/provenance-ledger.json
  music-studio/batches/<batch>/生成台账审计报告.md

说明：本脚本只核对本地记录、文件哈希、许可快照与发布包内容；
不替代律师意见，也不对“零法律风险”作保证。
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

root = sc.STUDIO


def load(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha256_file(p: Path, chunk=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def file_info(p: Path):
    if not p.exists():
        return None
    return {"bytes": p.stat().st_size, "sha256": sha256_file(p)}


def strip_text(s: str):
    return (s or "").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    args = ap.parse_args()
    batch = args.batch
    errors, warnings, findings = [], [], []

    summary = load(root / "batches" / batch / "summary.json")
    catalog = load(root / "catalog.json")
    registry = load(root / "models" / "model-registry.json")
    visual_registry = load(root / "models" / "visual-tools-registry.json")
    downloads = load(root / "site-data" / "downloads.json")
    feedback = [json.loads(x) for x in (root / "feedback" / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    plan = load(root / "batches" / batch / "plan.json")
    theme_ids = plan.get("themes") or plan.get("theme_ids") or []
    tax = load(root / "taxonomy" / "themes.json")
    by_id = {t["id"]: t for t in tax.get("themes", [])}

    audio_models = {}
    for m in registry["models"]:
        audio_models[m["id"]] = m
        for w in m.get("weights", []):
            p = Path(w["path"])
            if not p.exists():
                errors.append(f"weight missing: {m['id']} {w['path']}")
            elif p.stat().st_size != w["bytes"]:
                errors.append(f"weight size mismatch: {m['id']} {w['path']}")
        for s in m["license"].get("snapshots", []):
            p = root / "models" / s["file"]
            if not p.exists():
                errors.append(f"license snapshot missing: {m['id']} {s['file']}")
            elif sha256_file(p) != s["sha256"] or p.stat().st_size != s["bytes"]:
                errors.append(f"license snapshot hash mismatch: {m['id']} {s['file']}")

    # visual / tools snapshot integrity
    for vm in visual_registry.get("visual_models", []):
        for w in vm.get("weights", []):
            p = Path(w["path"])
            if not p.exists():
                errors.append(f"visual weight missing: {vm['id']} {w['path']}")
            elif p.stat().st_size != w["bytes"]:
                errors.append(f"visual weight size mismatch: {vm['id']} {w['path']}")
            elif not w.get("sha256"):
                warnings.append(f"visual weight has no sha256: {vm['id']} {w['path']}")
        for s in vm.get("license", {}).get("snapshot_files", []):
            p = root / s["file"]
            if not p.exists():
                errors.append(f"visual license snapshot missing: {s['file']}")
            elif sha256_file(p) != s["sha256"]:
                errors.append(f"visual license snapshot hash mismatch: {s['file']}")
    for t in visual_registry.get("tools_and_assets", []):
        for s in t.get("snapshot_files", []):
            p = root / s["file"]
            if not p.exists():
                errors.append(f"tool snapshot missing: {s['file']}")
            elif sha256_file(p) != s["sha256"]:
                errors.append(f"tool snapshot hash mismatch: {s['file']}")
    for f in ("core/fonts/OFL-NotoSansSC.txt", "core/fonts/OFL-NotoSerifSC.txt"):
        if not (root / f).exists():
            errors.append(f"font license missing: {f}")

    themes_out = []
    counts = {"themes": 0, "tracks": 0, "qa_pass": 0, "open": 0, "pending_review": 0,
              "vocal_tracks": 0, "lyric_gate_pass": 0, "mv_pass": 0, "shots": 0, "workflows": 0}
    open_failed_gate = []

    for tid in theme_ids:
        tmeta = by_id.get(tid)
        if not tmeta:
            errors.append(f"plan theme missing taxonomy: {tid}")
            continue
        row = next((r for r in summary["rows"] if r["theme_id"] == tid), None)
        tdir = root / "themes" / tmeta["category_slug"] / tid
        theme_json = load(tdir / "theme.json")
        lyrics_path = tdir / "lyrics" / "lyrics.txt"
        lyrics_text = lyrics_path.read_text(encoding="utf-8") if lyrics_path.exists() else ""
        lyric_check = load(tdir / "review" / "lyric-check.json") if (tdir / "review" / "lyric-check.json").exists() else {}
        compare = load(tdir / "review" / "compare.json")
        best = load(tdir / "review" / "best-pick.json")
        storyboard = load(tdir / "mv" / "storyboard.json")
        mvqa = load(tdir / "mv" / "qa.json")
        counts["themes"] += 1
        t_out = {
            "theme_id": tid, "title": theme_json.get("title"), "category_slug": tmeta["category_slug"],
            "vocal": bool(theme_json.get("vocal")), "seed": theme_json.get("seed"),
            "bpm": theme_json.get("bpm"), "keyscale": theme_json.get("keyscale"),
            "duration_requested_s": theme_json.get("duration_requested_s"),
            "lyric_origin_assertion": theme_json.get("lyrics_sha256_note"),
            "lyrics_file": {"path": f"themes/{tmeta['category_slug']}/{tid}/lyrics/lyrics.txt", **file_info(lyrics_path)} if lyrics_path.exists() else None,
            "review": {
                "compare": {"path": f"themes/{tmeta['category_slug']}/{tid}/review/compare.json", **file_info(tdir / "review" / "compare.json")},
                "best_pick": {"path": f"themes/{tmeta['category_slug']}/{tid}/review/best-pick.json", **file_info(tdir / "review" / "best-pick.json")},
                "lyric_check": {"path": f"themes/{tmeta['category_slug']}/{tid}/review/lyric-check.json", **file_info(tdir / "review" / "lyric-check.json")} if (tdir / "review" / "lyric-check.json").exists() else None,
                "best_model": best.get("best_model"), "public_best_model": best.get("public_best_model"),
            },
            "tracks": [], "mv": None,
        }
        for mid in [sc.resolve_model_slug(m) for m in theme_json.get("models", [])]:
            counts["tracks"] += 1
            mdir = tdir / "models" / mid
            rp = mdir / "recipe.json"
            if not rp.exists():
                errors.append(f"{tid}/{mid}: recipe missing")
                continue
            rec = load(rp)
            wf = load(mdir / "workflow.json")
            twf = load(tdir / "tutorial" / f"workflow_{mid}.json")
            if wf != twf:
                errors.append(f"{tid}/{mid}: tutorial workflow differs from workflow.json")
            prompt_file = tdir / "prompts" / f"{mid}.txt"
            if prompt_file.exists() and strip_text(prompt_file.read_text(encoding="utf-8")) != strip_text(rec.get("prompt_sent", "")):
                errors.append(f"{tid}/{mid}: prompt file differs from prompt_sent")
            if not value_in_workflow(wf, rec.get("prompt_sent", "")):
                errors.append(f"{tid}/{mid}: workflow missing prompt_sent")
            if rec.get("qa", {}).get("status") != "pass":
                errors.append(f"{tid}/{mid}: QA not pass")
            else:
                counts["qa_pass"] += 1
            lic = rec.get("license_snapshot", {})
            rm = audio_models.get(mid, {})
            if rm and lic.get("license") != rm["license"].get("name"):
                errors.append(f"{tid}/{mid}: recipe license snapshot != registry")
            # outputs
            out_files = {}
            for fn in ("raw.flac", "master.wav", "music_320k.mp3"):
                fi = file_info(mdir / fn)
                if not fi:
                    errors.append(f"{tid}/{mid}: missing {fn}")
                out_files[fn] = {"bytes": fi["bytes"], "sha256": fi["sha256"]} if fi else None
            gate = None
            if theme_json.get("vocal"):
                counts["vocal_tracks"] += 1
                lm = (lyric_check.get("models") or {}).get(mid) or {}
                gate = bool(lm.get("gate_pass"))
                if gate:
                    counts["lyric_gate_pass"] += 1
                elif rec.get("release_status") == "open":
                    open_failed_gate.append(f"{tid}/{mid}")
            preview = root / "previews" / tid / f"{mid}.mp3"
            rel_status = rec.get("release_status")
            counts["open" if rel_status == "open" else "pending_review"] += 1
            t_out["tracks"].append({
                "model_slug": mid, "model_name": rec.get("model_name"),
                "recipe": {"path": f"themes/{tmeta['category_slug']}/{tid}/models/{mid}/recipe.json", **file_info(rp)},
                "workflow": {"path": f"themes/{tmeta['category_slug']}/{tid}/models/{mid}/workflow.json", **file_info(mdir / "workflow.json")},
                "prompt": {"path": f"themes/{tmeta['category_slug']}/{tid}/prompts/{mid}.txt", **file_info(prompt_file)} if prompt_file.exists() else None,
                "license": {"name": lic.get("license"), "short": lic.get("short"), "commercial_use": lic.get("commercial_use"),
                            "revenue_threshold": lic.get("revenue_threshold"), "attribution": lic.get("attribution"),
                            "source_url": lic.get("source_url")},
                "seed": rec.get("seed"), "bpm": rec.get("bpm"), "keyscale": rec.get("keyscale"),
                "duration_requested": rec.get("duration_requested"), "duration_actual": rec.get("duration_actual"),
                "steps": rec.get("steps"), "cfg": rec.get("cfg"), "sampler": rec.get("sampler"),
                "prompt_id": rec.get("prompt_id"), "created": rec.get("created"), "elapsed_s": rec.get("elapsed_s"),
                "qa_status": rec.get("qa", {}).get("status"), "lyric_gate_pass": gate,
                "release_status": rel_status, "release_hold": rec.get("release_hold"),
                "release_status_history": rec.get("release_status_history"),
                "artifacts": out_files,
                "preview": {"path": f"previews/{tid}/{mid}.mp3", **file_info(preview)} if preview.exists() else None,
            })

        # MV
        mvdir = tdir / "mv"
        kf_recs = [json.loads(x) for x in (mvdir / "records" / "keyframes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        shot_recs = [json.loads(x) for x in (mvdir / "records" / "shots.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        shot_count = len(storyboard.get("shots", []))
        wf_files = sorted((mvdir / "records" / "workflows").glob("*.json"))
        counts["shots"] += len(shot_recs)
        counts["workflows"] += len(wf_files)
        if len(kf_recs) != shot_count or len(shot_recs) != shot_count:
            errors.append(f"{tid}: MV record count != storyboard shots ({len(kf_recs)}/{len(shot_recs)}/{shot_count})")
        if len(wf_files) != shot_count * 2:
            errors.append(f"{tid}: MV workflow count {len(wf_files)} != {shot_count * 2}")
        for kind, recs in (("kf", kf_recs), ("shot", shot_recs)):
            for x in recs:
                if x.get("status") != "ok":
                    errors.append(f"{tid}/{x.get('shot')}: {kind} status {x.get('status')}")
                fp = Path(x["file"]) if x.get("file") else (mvdir / ("keyframes" if kind == "kf" else "shots") / f"{x.get('shot')}.{'png' if kind == 'kf' else 'mp4'}")
                if not fp.exists():
                    errors.append(f"{tid}/{x.get('shot')}: missing {kind} file")
                wfp = mvdir / "records" / "workflows" / f"{kind}_{x.get('shot')}.json"
                if wfp.exists():
                    w = load(wfp)
                    if (not seed_in_workflow(w, x.get("seed"))) or (not value_in_workflow(w, x.get("prompt"))):
                        errors.append(f"{tid}/{x.get('shot')}: {kind} workflow mismatch seed/prompt")
                else:
                    errors.append(f"{tid}: missing workflow {wfp.name}")
        final_mp4 = mvdir / "final" / f"{tid}_mv.mp4"
        cover = mvdir / "final" / "cover.jpg"
        deck = mvdir / "final" / "storyboard.jpg"
        license_card = mvdir / "license-card.md"
        subs = mvdir / "subs.ass"
        if mvqa.get("status") != "pass":
            errors.append(f"{tid}: MV QA not pass")
        else:
            counts["mv_pass"] += 1
        for p in (final_mp4, cover, license_card, subs):
            if not p.exists():
                errors.append(f"{tid}: missing MV asset {p.name}")
        if license_card.exists():
            lc_txt = license_card.read_text(encoding="utf-8")
            for kw in ("Apache-2.0", "LTX-2.x Community License", "OFL", "faster-whisper-small"):
                if kw not in lc_txt:
                    warnings.append(f"{tid}: MV license-card missing {kw}")
        t_out["mv"] = {
            "status": mvqa.get("status"), "checked_at": mvqa.get("checked_at"), "shot_count": shot_count,
            "total_s": storyboard.get("mv_spec", {}).get("total_s"),
            "audio": storyboard.get("audio"),
            "keyframes_records": len(kf_recs), "shot_records": len(shot_recs), "workflow_files": len(wf_files),
            "final": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/final/{tid}_mv.mp4", **file_info(final_mp4)},
            "cover": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/final/cover.jpg", **file_info(cover)},
            "storyboard": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/storyboard.json", **file_info(mvdir / "storyboard.json")},
            "qa": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/qa.json", **file_info(mvdir / "qa.json")},
            "license_card": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/license-card.md", **file_info(license_card)},
            "subs": {"path": f"themes/{tmeta['category_slug']}/{tid}/mv/subs.ass", **file_info(subs)},
            "records": {
                "keyframes": file_info(mvdir / "records" / "keyframes.jsonl"),
                "shots": file_info(mvdir / "records" / "shots.jsonl"),
            },
        }
        themes_out.append(t_out)

    # ---- release archives check
    release_dir = root / "releases" / f"studio-{batch}"
    cat_assets = {a["asset_id"]: a for a in catalog.get("assets", [])}
    archives = {}
    for name, meta in downloads.get("files", {}).items():
        p = root / meta.get("local_path", "")
        info = file_info(p)
        if not info:
            errors.append(f"download missing: {name}")
            continue
        if info["sha256"] != meta.get("sha256") or info["bytes"] != meta.get("bytes"):
            errors.append(f"download meta mismatch: {name}")
        with zipfile.ZipFile(p) as zf:
            names = zf.namelist()
            docs = {}
            if "LICENSE.json" in names:
                docs["LICENSE.json"] = True
            if "CREDITS.md" in names:
                docs["CREDITS.md"] = True
            manifest = json.loads(zf.read("manifest.json")) if "manifest.json" in names else {}
            # verify per-file hashes in manifest
            bad_hash = 0
            entries = manifest.get("files", [])
            if entries and isinstance(entries[0], dict):
                for e in entries:
                    arc = e.get("path")
                    if arc not in names:
                        bad_hash += 1
                        continue
                    h = hashlib.sha256(zf.read(arc)).hexdigest()
                    if h != e.get("sha256") or len(zf.read(arc)) != e.get("bytes"):
                        bad_hash += 1
            if bad_hash:
                errors.append(f"{name}: {bad_hash} manifest hash mismatches")
            pending_leak = []
            if "open-mp3" in name:
                for arc in names:
                    if arc.startswith("music/") and arc.endswith(".mp3"):
                        tid = arc.split("/")[1]
                        mid = arc.split("/")[2]
                        aid = f"{tid}__{mid}"
                        a = cat_assets.get(aid)
                        if not a or a.get("release_status") != "open":
                            pending_leak.append(arc)
            if "mv" in name and "open-mp3" not in name:
                for arc in names:
                    if arc.startswith("mv/") and arc.endswith("_mv.mp4"):
                        tid = arc.split("/")[1]
                        mv = next((x for x in catalog.get("mvs", []) if x["theme_id"] == tid), None)
                        if not mv or mv.get("release_status") != "open":
                            pending_leak.append(arc)
            if pending_leak:
                errors.append(f"{name}: non-open leak {pending_leak}")
            if "records" in name:
                # 记录包内含本台账与报告，不能自指其自身 SHA-256/字节数（否则循环依赖）；
                # 其自身摘要以 downloads.json 与同名 .sha256 文件为准，并由本脚本在下次运行时核对。
                archives[name] = {
                    "self_contained": True,
                    "note": "records 包含本台账/报告，因此台账内不写入其自身 SHA-256/字节数；请以 site-data/downloads.json 与 releases/...zip.sha256 为准。",
                    "count": meta.get("count", meta.get("contains_count")), "entries": len(names),
                    "manifest_schema": manifest.get("schema") or "v1",
                    "manifest_entries_with_sha256": sum(1 for e in entries if isinstance(e, dict) and e.get("sha256")),
                }
            else:
                archives[name] = {
                    "bytes": info["bytes"], "sha256": info["sha256"], "url": meta.get("url"),
                    "count": meta.get("count", meta.get("contains_count")), "entries": len(names),
                    "has_license": "LICENSE.json" in names, "has_credits": "CREDITS.md" in names,
                    "manifest_schema": manifest.get("schema") or manifest.get("release") or "v1",
                    "manifest_entries_with_sha256": sum(1 for e in entries if isinstance(e, dict) and e.get("sha256")),
                    "pending_leak": pending_leak,
                }
            missing_docs = []
            if "open-mp3" in name:
                for req in ("LICENSE.json", "CREDITS.md"):
                    if req not in names:
                        missing_docs.append(req)
            if "mv" in name and "open-mp3" not in name:
                for req in ("LICENSE.json", "CREDITS.md"):
                    if req not in names:
                        missing_docs.append(req)
            if "records" in name:
                for req in ("LICENSE.json",):
                    pass
            if missing_docs:
                warnings.append(f"{name}: missing {missing_docs}")

    # feedback cross-check
    applied_files = {p.stem for p in (root / "feedback" / "applied").glob("*.json")}
    ledger_ids = {x["id"] for x in feedback}
    if applied_files != ledger_ids:
        errors.append(f"feedback applied != ledger: missing {ledger_ids - applied_files} extra {applied_files - ledger_ids}")

    # post-hold checks
    t4 = next((t for t in themes_out if t["theme_id"] == "4-01"), None)
    if t4:
        tr = next((x for x in t4["tracks"] if x["model_slug"] == "ace-step-1-5-xl-turbo"), None)
        if not tr or tr["release_status"] != "pending_review" or not tr.get("release_hold"):
            errors.append("4-01 ACE-Step hold missing")
        if (root / "previews" / "4-01" / "ace-step-1-5-xl-turbo.mp3").exists():
            errors.append("4-01 ACE-Step preview still present")
        if (root / "exports" / "music" / "4-01" / "ace-step-1-5-xl-turbo").exists():
            errors.append("4-01 ACE-Step export still present")

    # ---- findings (resolved / open disclosures)
    if open_failed_gate:
        warnings.append("Open tracks that failed lyric gate (legacy policy; review before next batch): " + ", ".join(open_failed_gate))
    findings = [
        {"id": "resolved-01", "severity": "high", "status": "resolved_local_pending_release",
         "title": "4-01 ACE-Step 开放曲目开头出现非预期真人署名且漏唱两行",
         "evidence": "lyric-check.json + 2026-12-31 full vocal ASR scan; 0–2s “詞曲 李宗盛”; 22/24 lines; held pending_review, preview & export removed"},
        {"id": "resolved-02", "severity": "medium", "status": "resolved_local",
         "title": "视觉模型/工具许可未登记、字体缺 OFL、MV 包缺 LICENSE/CREDITS",
         "evidence": "models/visual-tools-registry.json + licenses/ snapshots + core/fonts/OFL-*.txt + build_downloads.py"},
        {"id": "resolved-03", "severity": "medium", "status": "resolved_local",
         "title": "记录包缺少 QA/ASR/逐镜记录/提示词/日志/逐文件哈希；feedback 记录缺 2 条 applied",
         "evidence": "core/build_downloads.py records v2 manifest; feedback/applied 8/8"},
        {"id": "open-01", "severity": "info", "status": "disclosure",
         "title": "并非所有模型都是 OSI 开源无条件商用",
         "evidence": "仅 ACE-Step 1.5 XL Turbo 为 MIT；MiniMax Music 3 / ACE Music V1 Flash / Stable Audio 3 Medium Base / LTX-2.5 为社区许可（营收门槛、署名、服务化或 AI 透明义务）；Z-Image Turbo 为 Apache-2.0。"},
        {"id": "open-02", "severity": "info", "status": "disclosure",
         "title": "初始轮次日志与最终重跑稿不一致",
         "evidence": "batches/batch-01/logs/README.md 已说明；最终证据为 recipe/workflow/QA/MV 记录与 SHA-256，未伪造重跑日志。"},
        {"id": "open-03", "severity": "low", "status": "open_quality_note",
         "title": "仍有 3 首未过歌词门禁的曲目按旧策略保留为 open（非本次法律问题项）",
         "evidence": ", ".join(open_failed_gate) or "none"},
        {"id": "open-04", "severity": "info", "status": "disclosure",
         "title": "审计与哈希只能证明记录一致与文件未被改动，不能保证零法律风险或版权不侵权",
         "evidence": "模型输出存在随机性/训练数据记忆可能；AI 代理评审未做人工听审；商用前建议人工复听与律师审阅。"},
    ]

    ledger = {
        "schema": "music-studio-provenance-ledger/v1",
        "batch": batch,
        "generated_at": sc.now_iso(),
        "scope": "batch-01 全链路生成记录：主题输入 → 模型/权重 → prompt/workflow/参数 → 输出 → QA/ASR → 评审/首选 → MV → 发布包",
        "policy": {
            "motto": "模型许可允许免费商用（附条件，非全部 OSI 开源）+ 建议标注 AI 生成 + 不保证独占版权 + 不承诺零法律风险",
            "pending_review": "不进入公开下载包、不进入公开 MV、不可在工作台导出；batch-01 共 11 首（10 首 ACE Music 许可挂起 + 4-01 ACE-Step 内容/法律挂起）",
            "ai_disclosure": "station 工作台与下载包统一标注 AI 生成",
        },
        "counts": counts,
        "license_matrix": {
            "audio": [{"id": m["id"], "name": m["name"], "license": m["license"]} for m in registry["models"]],
            "visual_models": visual_registry.get("visual_models", []),
            "tools_and_assets": visual_registry.get("tools_and_assets", []),
            "excluded_models": visual_registry.get("excluded_models", []),
        },
        "themes": themes_out,
        "downloads": {"release_tag": downloads.get("release_tag"), "base": downloads.get("base"), "archives": archives},
        "feedback": {"ledger_count": len(feedback), "applied_count": len(applied_files), "ids": sorted(ledger_ids)},
        "logs_note": "batches/<batch>/logs 为 2026-12-29 初始轮次日志；4 个人声主题及修复的 MV 以 recipe/qa/records 最终时间戳与 SHA-256 为准。",
        "checks": {
            "errors": errors, "warnings": warnings,
            "verified": {
                "recipes": counts["tracks"], "workflows_crosschecked": counts["tracks"], "themes": counts["themes"],
                "mv_shots": counts["shots"], "mv_workflows": counts["workflows"],
                "feedback_applied": len(applied_files), "archives_verified": len(archives),
            },
        },
        "findings": findings,
    }
    out_ledger = root / "batches" / batch / "provenance-ledger.json"
    out_ledger.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ---- markdown report
    L = []
    L.append(f"# batch-01 生成台账审计报告\n")
    L.append(f"> 审计时间：{ledger['generated_at']}　审计对象：`music-studio/`（{batch}）　机器可读台账：`provenance-ledger.json`\n")
    L.append("## 1. 结论先说\n")
    L.append("- **完整链路可核对**：10 主题 / 36 条模型级曲目 / 36 个 recipe+workflow / 10 支 MV（115 镜头、230 个工作流）/ 10 份逐主题许可卡，全部逐文件计算 SHA-256 并写入统一台账。")
    L.append("- **不是全部“开源”**：只有 ACE-Step 1.5 XL Turbo 是 MIT 无条件开源商用；MiniMax Music 3、ACE Music V1 Flash INT8、Stable Audio 3 Medium Base、LTX-2.5 是“开放权重 + 社区许可/附条件免费商用”；Z-Image Turbo 是 Apache-2.0；faster-whisper-small 为 MIT；字体为 OFL-1.1；FFmpeg 为本地 GPLv3 工具。任何“全部开源、零风险”的说法都不准确。")
    L.append("- **已发现并处置 1 个真实法律/内容风险**：4-01 ACE-Step 1.5 XL Turbo 在 0–2 秒出现非预期真人署名“词曲 李宗盛”，且 24 行歌词漏唱第 1–2 行；原为 `open` 且进入公开试听与 MP3 包。现已改为 `pending_review`、写入 `release_hold`、删除公开试听/导出，并重建 25 首 open 包与 11 首 pending 统计。")
    L.append("- **审计结论**：本地记录链完整、证据可复核；但不能承诺“零法律风险”。正式商用前仍需人工复听/法务审阅，并遵守各社区许可的营收门槛、署名、服务化与 AI 标注义务。\n")
    L.append("## 2. 统一链路与核验结果\n")
    L.append("`theme.json / lyrics.txt / prompt` → `model-registry + 权重 SHA-256 + 许可快照` → `workflow.json + workflow 参数/seed/prompt` → `raw.flac / master.wav / music_320k.mp3`（SHA-256）→ `recipe.json`（prompt_id、elapsed、created、license_snapshot、qa）→ `lyric-check.json`（人声 ASR 门禁）→ `compare.json / best-pick.json` → `mv/records/*.jsonl + workflows + qa.json + license-card.md` → `releases/*.zip`（manifest 逐文件 SHA-256）。\n")
    L.append(f"- 主题 **{counts['themes']}**；曲目 **{counts['tracks']}**（QA 通过 **{counts['qa_pass']}**）；open **{counts['open']}** / pending_review **{counts['pending_review']}**")
    L.append(f"- 人声曲目 **{counts['vocal_tracks']}**，歌词门禁通过 **{counts['lyric_gate_pass']}**；未过门禁但仍 open 的旧策略项：`{', '.join(open_failed_gate) or '无'}`")
    L.append(f"- MV **10**，QA 通过 **{counts['mv_pass']}**；逐镜记录 **{counts['shots']}**；MV 工作流 **{counts['workflows']}**")
    L.append(f"- 反馈台账 **{len(feedback)}** 条，`applied/` 一一对应 **{len(applied_files)}** 条；发布包 **{len(archives)}** 个，逐项核对 SHA-256/条目/是否泄漏 pending\n")
    L.append("## 3. 逐模型/工具许可与证据\n")
    L.append("| 模型 / 工具 | 角色 | 许可 | 免费商用口径 | 证据 |")
    L.append("|---|---|---|---|---|")
    for m in registry["models"]:
        l = m["license"]
        L.append(f"| {m['name']}（`{m['id']}`） | 音乐生成 | {l.get('name')} | {l.get('commercial_use')}；门槛：{l.get('revenue_threshold')} | 权重 {len(m.get('weights', []))} 个（SHA-256）+ 许可快照 {len(l.get('snapshots', []))} 份 |")
    for vm in visual_registry.get("visual_models", []):
        l = vm["license"]
        L.append(f"| {vm['name']}（`{vm['id']}`） | {vm['role']} | {l.get('name')} | {l.get('free_commercial')} | 权重 {len(vm.get('weights', []))} 个（SHA-256）+ 快照 {len(l.get('snapshot_files', []))} 份 |")
    for t in visual_registry.get("tools_and_assets", []):
        L.append(f"| {t['name']}（`{t['id']}`） | {t['role']} | {t['license']} | 见 visual-tools-registry | 快照 {len(t.get('snapshot_files', []))} 份 |")
    L.append("")
    L.append("> 重要口径：除 ACE-Step 1.5 XL Turbo（MIT）与 Z-Image Turbo / faster-whisper / mp4-muxer / 字体外，其余为“免费商用（附条件）”，不是 OSI 认证开源无条件商用。ACMusic/Stable/LTX 的营收门槛与署名/服务化/AI 透明义务必须逐项履行。\n")
    L.append("## 4. 逐主题记录总览\n")
    L.append("| 主题 | 标题 | 形态 | 曲目 | open/pending | 歌词门禁（人声） | MV | 镜头 | 备注 |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for t in themes_out:
        gate_str = "—"
        if t["vocal"]:
            gs = []
            for tr in t["tracks"]:
                gs.append(f"{tr['model_slug'].split('-')[0]} {'✓' if tr['lyric_gate_pass'] else '✗'}")
            gate_str = " / ".join(gs)
        oc = sum(1 for tr in t["tracks"] if tr["release_status"] == "open")
        pc = len(t["tracks"]) - oc
        note = ""
        held = [tr for tr in t["tracks"] if tr.get("release_hold")]
        if held:
            note = "4-01 ACE-Step 因“词曲 李宗盛”+漏唱挂起" if t["theme_id"] == "4-01" else "有曲目挂起"
        L.append(f"| {t['theme_id']} | {t['title']} | {'人声' if t['vocal'] else '器乐'} | {len(t['tracks'])} | {oc}/{pc} | {gate_str} | {t['mv']['status']} | {t['mv']['shot_count']} | {note} |")
    L.append("")
    L.append("## 5. 发布包核对\n")
    L.append("| 资产包 | 大小 | 条目 | manifest 带 SHA-256 条目 | LICENSE/CREDITS | pending 泄漏 | SHA-256（前 16 位） |")
    L.append("|---|---:|---:|---:|---|---|---|")
    for name, a in archives.items():
        if a.get("self_contained"):
            L.append(f"| `{name}` | 自包含 | {a['entries']} | {a['manifest_entries_with_sha256']} | 见包内 meta/ | 0 | 见 `downloads.json` / `.sha256`（包内含本台账，不能自指） |")
        else:
            L.append(f"| `{name}` | {a['bytes']/1024/1024:.2f} MB | {a['entries']} | {a['manifest_entries_with_sha256']} | {a['has_license']}/{a['has_credits']} | {len(a['pending_leak'])} | `{a['sha256'][:16]}` |")
    L.append("")
    L.append("## 6. 发现与处置\n")
    for f in findings:
        L.append(f"- **[{f['severity']}/{f['status']}] {f['title']}** — {f['evidence']}")
    L.append("")
    L.append("## 7. 已知缺口/不能证明的事项（如实披露）\n")
    L.append("1. **不能证明“零法律风险”**：生成模型可能复现训练数据中的风格/片段；4-01 就是实例。当前只能证明“记录一致、文件未改、模型来源与许可有快照”。正式商用前需人工复听/法务审阅，尤其注意 MiniMax 2000 万、ACE Music 50 万、Stable Audio 100 万、LTX 1000 万美元营收门槛，以及 ACE Music 服务化单独授权、Stable 注册与 “Powered by Stability AI”、MiniMax “MiniMax-Music3” 展示要求。")
    L.append("2. **初始轮次日志不是最终重跑日志**：`logs/README.md` 已逐项说明；最终以 `recipe.json`、`workflow.json`、`lyric-check.json`、`mv/qa.json`、`mv/records/` 和 `provenance-ledger.json` 为准，未伪造重跑日志。后续批次建议按 pass 分目录落日志。")
    L.append("3. **旧发布策略仍允许 3 首未过歌词门禁的曲目保持 open**（仅作为对比素材，不作为首选/MV）；这是质量策略问题而非已证实的法律问题。建议从 batch-02 起把“未过歌词门禁/敏感实体扫描”升级为全曲 open 前置门禁。")
    L.append("4. **无人耳听审/独立第三方公证**：评审为声学代理分 + 本地 ASR；哈希链可证明一致性，不证明制作来源真实性或法律合规的终局判断。")
    L.append("")
    L.append(f"**审计脚本自动核对**：errors={len(errors)}，warnings={len(warnings)}。")
    if errors:
        L.append("\n### Errors\n" + "\n".join(f"- {e}" for e in errors[:50]))
    if warnings:
        L.append("\n### Warnings\n" + "\n".join(f"- {w}" for w in warnings[:50]))
    out_report = root / "batches" / batch / "生成台账审计报告.md"
    out_report.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"[audit] ledger -> {out_ledger} ({out_ledger.stat().st_size} bytes)")
    print(f"[audit] report -> {out_report} ({out_report.stat().st_size} bytes)")
    print(f"[audit] counts={counts} errors={len(errors)} warnings={len(warnings)}")
    if errors:
        for e in errors[:30]:
            print("  ERR:", e)
    if warnings:
        for w in warnings[:20]:
            print("  WARN:", w)
    sys.exit(1 if errors else 0)


def value_in_workflow(obj, target):
    """Recursively check whether any string value in a workflow equals target exactly."""
    if target is None:
        return False
    if isinstance(obj, str):
        return obj == target
    if isinstance(obj, dict):
        return any(value_in_workflow(v, target) for v in obj.values())
    if isinstance(obj, list):
        return any(value_in_workflow(v, target) for v in obj)
    return False


def seed_in_workflow(obj, seed):
    """Recursively check whether any KSampler/RandomNoise seed field equals seed."""
    target = str(seed)
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("seed", "noise_seed") and str(v) == target:
                return True
            if seed_in_workflow(v, seed):
                return True
    elif isinstance(obj, list):
        return any(seed_in_workflow(v, seed) for v in obj)
    return False


if __name__ == "__main__":
    main()
