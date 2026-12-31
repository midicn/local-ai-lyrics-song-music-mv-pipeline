# -*- coding: utf-8 -*-
"""
check_catalog.py — Phase 0 / S6 回归门禁（v3 §11）。

校验范围：
  1. 220 主题 / 779 期望曲目 / 22 批计划一致；当前批（默认 batch-01）10 主题 / 36 曲 / 10 MV。
  2. 模型 slug（4 个固定）、无旧代号残留（映射表与许可原文快照除外）、人声主题不含 Stable Audio 3 Medium Base。
  3. recipe 必填字段与 release_status 默认值（ACE Music V1 Flash 必须 pending_review）、采样率正确。
  4. exports 不含 pending/rejected；open 曲目均有导出文件。
  5. site-data schema v2：220 主题详情、library 36、open 25 / pending 11、open 有预览与下载引用、pending 无下载。
  6. 路径不含空格/中文标点；模型/主题目录 slug 化。
  7. feedback ledger、queue_state、projection 落盘与下载包 SHA-256。
用法：python check_catalog.py [--batch batch-01]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

MODEL_MAP = sc.load_model_id_map()
ALIAS_RE = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(a) for a in MODEL_MAP) + r")(?![A-Za-z0-9_])")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
BAD_PATH_RE = re.compile(r"[\s\u4e00-\u9fff·，。、；：！？（）【】《》“”‘’]")
EXPECTED_SR = {
    "ace-step-1-5-xl-turbo": 48000,
    "minimax-music-3": 44100,
    "ace-music-v1-flash": 48000,
    "stable-audio-3-medium-base": 44100,
}
TEXT_SCAN_EXTS = {".json", ".jsonl", ".md", ".txt", ".ass", ".py", ".log", ".csv", ".html", ".ps1"}
RECIPE_REQUIRED = [
    "model_id", "model_slug", "model_name", "weight_file", "license_snapshot", "prompt_master", "prompt_sent",
    "seed", "duration_requested", "duration_actual", "native_sample_rate", "steps", "cfg", "sampler",
    "elapsed_s", "lufs", "true_peak", "mastering", "params_sent", "qa", "release_status", "ai_generated", "created",
]


def sha256_file(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    ap.add_argument("--skip-hash", action="store_true", help="skip SHA-256 verification of release bundles")
    args = ap.parse_args()
    E, W = [], []

    def err(msg):
        E.append(msg)

    def warn(msg):
        W.append(msg)

    def j(p):
        return sc.load_json(p) or {}

    reg = j(sc.MODELS_JSON)
    tax = j(sc.STUDIO / "taxonomy" / "themes.json")
    cats = j(sc.STUDIO / "taxonomy" / "categories.json")
    catalog = j(sc.STUDIO / "catalog.json")
    home = j(sc.STUDIO / "site-data" / "home.json")
    lib = j(sc.STUDIO / "site-data" / "library.json")
    idx = j(sc.STUDIO / "site-data" / "themes_index.json")
    mvs = j(sc.STUDIO / "site-data" / "mvs.json")
    downloads = j(sc.STUDIO / "site-data" / "downloads.json")
    plan = j(sc.STUDIO / "batches" / args.batch / "plan.json")
    bplan = j(sc.STUDIO / "batches" / "plan.json")

    # ---- 1. registry / map
    models = reg.get("models", [])
    slugs = [m.get("id") for m in models]
    if len(slugs) != 4 or any(not SLUG_RE.match(s or "") for s in slugs):
        err(f"registry slugs invalid: {slugs}")
    if set(slugs) != set(EXPECTED_SR):
        err(f"registry slugs mismatch expected pool: {slugs}")
    if reg.get("schema") != "music-studio/model-registry/v2":
        err(f"registry schema != v2: {reg.get('schema')}")
    if reg.get("authoritative_plan") != "AI音乐工坊与教学管线总规划-v3.md":
        err(f"registry authoritative_plan stale: {reg.get('authoritative_plan')}")
    pol = reg.get("policy", {})
    if set(pol.get("vocal_models", [])) != {"ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"}:
        err(f"policy vocal_models mismatch: {pol.get('vocal_models')}")
    if set(pol.get("instrumental_models", [])) != set(EXPECTED_SR):
        err(f"policy instrumental_models mismatch: {pol.get('instrumental_models')}")
    if "stable-audio-3-medium-base" in pol.get("vocal_models", []):
        err("Stable Audio 3 Medium Base must not be in vocal_models")
    for m in models:
        slug = m.get("id")
        nsr = (m.get("capabilities") or {}).get("native_sample_rate")
        if slug in EXPECTED_SR and nsr != EXPECTED_SR[slug]:
            err(f"registry native_sample_rate wrong for {slug}: {nsr} != {EXPECTED_SR[slug]}")
        if m.get("release_status_default") is None:
            err(f"registry missing release_status_default: {slug}")
        if slug == "ace-music-v1-flash" and m.get("release_status_default") != "pending_review":
            err("ACE Music V1 Flash default release_status must be pending_review")

    # ---- 2. taxonomy & batch plan
    themes = tax.get("themes", [])
    if len(themes) != 220:
        err(f"taxonomy themes != 220: {len(themes)}")
    if sum(int(t.get("tracks_expected") or 0) for t in themes) != 779:
        err(f"taxonomy tracks_expected sum != 779: {sum(int(t.get('tracks_expected') or 0) for t in themes)}")
    cat_slugs = [c.get("slug") for c in cats.get("categories", [])]
    if len(cat_slugs) != 22 or any(not SLUG_RE.match(s or "") for s in cat_slugs):
        err(f"category slugs invalid or count != 22: {cat_slugs}")
    for t in themes:
        if not SLUG_RE.match(t.get("category_slug") or ""):
            err(f"theme {t.get('id')} category_slug invalid: {t.get('category_slug')}")
        mlist = t.get("models", [])
        if len(mlist) != int(t.get("tracks_expected") or 0):
            err(f"theme {t.get('id')} tracks_expected {t.get('tracks_expected')} != models {len(mlist)}")
        if t.get("vocal") and "stable-audio-3-medium-base" in mlist:
            err(f"vocal theme {t.get('id')} contains Stable Audio 3 Medium Base")
        for s in mlist:
            if s not in EXPECTED_SR:
                err(f"theme {t.get('id')} unknown model slug {s}")
    batches = bplan.get("batches", [])
    if len(batches) != 22:
        err(f"batches/plan.json batches != 22: {len(batches)}")
    all_batch_themes = [tid for b in batches for tid in b.get("themes", [])]
    if len(all_batch_themes) != 220 or len(set(all_batch_themes)) != 220:
        err(f"batch plan does not cover 220 unique themes: total={len(all_batch_themes)} unique={len(set(all_batch_themes))}")
    if set(all_batch_themes) != {t["id"] for t in themes}:
        err("batch plan theme ids != taxonomy theme ids")
    plan_tids = plan.get("themes", [])
    exp_tracks = sum(int(t.get("tracks_expected") or 0) for t in themes if t["id"] in plan_tids)
    if len(plan_tids) != plan.get("theme_count"):
        err(f"{args.batch} theme_count mismatch plan {plan.get('theme_count')} vs themes {len(plan_tids)}")
    if exp_tracks != plan.get("tracks_expected"):
        err(f"{args.batch} tracks_expected mismatch plan {plan.get('tracks_expected')} vs taxonomy sum {exp_tracks}")

    # ---- 3. catalog counts
    c = catalog.get("counts", {})
    if catalog.get("schema") != "music-studio-catalog/v2":
        err(f"catalog schema != v2: {catalog.get('schema')}")
    if c.get("themes_total") != 220:
        err(f"catalog themes_total != 220: {c.get('themes_total')}")
    if c.get("themes_published") != len(plan_tids):
        err(f"catalog themes_published {c.get('themes_published')} != plan {len(plan_tids)}")
    if c.get("tracks_total") != exp_tracks:
        err(f"catalog tracks_total {c.get('tracks_total')} != expected {exp_tracks}")
    if c.get("mvs") != plan.get("mv_expected"):
        err(f"catalog mvs {c.get('mvs')} != plan mv_expected {plan.get('mv_expected')}")
    if c.get("themes_published") == 220:
        if c.get("tracks_total") != 779 or c.get("mvs") != 220:
            err(f"all batches complete but counts wrong: tracks={c.get('tracks_total')} mvs={c.get('mvs')}")

    # ---- 4. themes detail + recipes + exports
    detail_dir = sc.STUDIO / "site-data" / "themes"
    detail_files = sorted(detail_dir.glob("*.json"))
    if len(detail_files) != 220:
        err(f"site-data/themes detail files != 220: {len(detail_files)}")
    published = []
    tracks_all = []
    for p in detail_files:
        d = j(p)
        if d.get("schema") != "music-studio-site-data/v2":
            err(f"{p.name}: schema != v2")
        if d.get("published"):
            published.append(d)
            tracks_all.extend(d.get("tracks", []))
    if len(published) != len(plan_tids):
        err(f"published detail count {len(published)} != plan {len(plan_tids)}")
    if len(tracks_all) != exp_tracks:
        err(f"published detail tracks sum {len(tracks_all)} != expected {exp_tracks}")
    # vocal themes have 3 tracks / instrumental 4
    for d in published:
        tid = d["theme_id"]
        tdir = sc.STUDIO / "themes" / d["category_slug"] / tid
        theme = j(tdir / "theme.json")
        if not theme:
            err(f"{tid}: theme.json missing")
            continue
        expected_n = 3 if theme.get("vocal") else 4
        if len(d.get("tracks", [])) != expected_n:
            err(f"{tid}: tracks {len(d.get('tracks', []))} != expected {expected_n}")
        if theme.get("vocal") and "stable-audio-3-medium-base" in [x["model_slug"] for x in d.get("tracks", [])]:
            err(f"{tid}: vocal theme has Stable Audio 3 Medium Base")
        if not d.get("best_pick") or not d.get("public_best_pick"):
            err(f"{tid}: missing best_pick or public_best_pick")
        if d.get("public_best_pick") and d["public_best_pick"].get("release_status") != "open":
            err(f"{tid}: public_best_pick not open")
        for tr in d.get("tracks", []):
            slug = tr["model_slug"]
            if slug not in EXPECTED_SR:
                err(f"{tid}/{slug}: unknown model slug")
            if tr.get("model_id") != slug:
                err(f"{tid}/{slug}: model_id != slug")
            if slug == "ace-music-v1-flash" and tr.get("release_status") != "pending_review":
                err(f"{tid}/{slug}: ACE Music V1 Flash must be pending_review")
            if tr.get("release_status") == "pending_review" and tr.get("download") is not None:
                err(f"{tid}/{slug}: pending_review exposed download")
            if tr.get("release_status") == "open" and tr.get("qa_status") == "pass":
                if not tr.get("download"):
                    err(f"{tid}/{slug}: open track missing download")
                if not tr.get("preview"):
                    err(f"{tid}/{slug}: open track missing preview")
                else:
                    pv = sc.STUDIO / "previews" / tid / f"{slug}.mp3"
                    if not pv.exists() or pv.stat().st_size > 600 * 1024:
                        err(f"{tid}/{slug}: preview missing or >600KB")
                    pvd = sc.STUDIO.parents[1] / "ai-music-studio" / tr["preview"]
                    if not pvd.exists():
                        err(f"{tid}/{slug}: projected preview missing: {pvd}")
            # recipe checks
            mdir = tdir / "models" / slug
            rec = j(mdir / "recipe.json")
            if not rec:
                err(f"{tid}/{slug}: recipe.json missing")
                continue
            for k in RECIPE_REQUIRED:
                if k not in rec or rec[k] is None:
                    err(f"{tid}/{slug}: recipe missing {k}")
            if rec.get("model_id") != slug or rec.get("model_slug") != slug:
                err(f"{tid}/{slug}: recipe model_id/model_slug mismatch")
            if rec.get("native_sample_rate") != EXPECTED_SR.get(slug):
                err(f"{tid}/{slug}: recipe native_sample_rate {rec.get('native_sample_rate')} != {EXPECTED_SR.get(slug)}")
            rawsr = (((rec.get("qa") or {}).get("metrics") or {}).get("raw") or {}).get("sample_rate")
            if rawsr and rawsr != EXPECTED_SR.get(slug):
                err(f"{tid}/{slug}: qa raw sample_rate {rawsr} != {EXPECTED_SR.get(slug)}")
            if rec.get("release_status") != tr.get("release_status"):
                err(f"{tid}/{slug}: recipe/catalog release_status mismatch")
            if rec.get("qa", {}).get("status") != "pass":
                err(f"{tid}/{slug}: qa status is {rec.get('qa', {}).get('status')}")
            # export checks
            exp_dir = sc.STUDIO / "exports" / "music" / tid / slug
            exp_file = exp_dir / "music_320k.mp3"
            if tr.get("release_status") == "open" and rec.get("qa", {}).get("status") == "pass":
                if not exp_file.exists():
                    err(f"{tid}/{slug}: export mp3 missing")
            else:
                if exp_file.exists():
                    err(f"{tid}/{slug}: pending/rejected must not be exported")

    # exports count & no stray pending dirs
    export_root = sc.STUDIO / "exports" / "music"
    exported = sorted(export_root.glob("*/*/music_320k.mp3")) if export_root.exists() else []
    if len(exported) != c.get("tracks_open"):
        err(f"export count {len(exported)} != tracks_open {c.get('tracks_open')}")
    for p in export_root.glob("*/*/*") if export_root.exists() else []:
        if p.is_dir():
            err(f"unexpected dir under export model dir: {p}")

    # ---- 5. site-data root
    if home.get("schema") != "music-studio-site-data/v2":
        err("home.json schema v2 missing")
    if idx.get("count") != 220 or len(idx.get("themes", [])) != 220:
        err(f"themes_index count != 220: {idx.get('count')}")
    if len(lib.get("assets", [])) != len(tracks_all):
        err(f"library assets {len(lib.get('assets', []))} != detail tracks {len(tracks_all)}")
    if len(mvs.get("mvs", [])) != plan.get("mv_expected"):
        err(f"mvs.json count {len(mvs.get('mvs', []))} != {plan.get('mv_expected')}")
    hc = home.get("counts", {})
    if hc.get("tracks_open") != c.get("tracks_open") or hc.get("tracks_pending_review") != c.get("tracks_pending_review"):
        err(f"home counts open/pending mismatch: {hc}")
    open_cnt = sum(1 for t in tracks_all if t.get("release_status") == "open" and t.get("qa_status") == "pass")
    pending_cnt = sum(1 for t in tracks_all if t.get("release_status") == "pending_review")
    if open_cnt != c.get("tracks_open") or pending_cnt != c.get("tracks_pending_review"):
        err(f"open/pending mismatch: detail open={open_cnt} pending={pending_cnt} vs catalog {c.get('tracks_open')}/{c.get('tracks_pending_review')}")
    # per open asset preview & download
    for a in lib.get("assets", []):
        slug = a.get("model_slug")
        if a.get("model_id") != slug:
            err(f"library {a.get('asset_id')}: model_id != model_slug")
        if a.get("release_status") == "open" and a.get("qa_status") == "pass":
            if not a.get("download") or not a.get("preview"):
                err(f"library {a.get('asset_id')}: open asset missing download/preview")
            if a.get("download", {}).get("bundle") not in downloads.get("files", {}):
                err(f"library {a.get('asset_id')}: bundle not in downloads.json")
        elif a.get("release_status") == "pending_review":
            if a.get("download") is not None:
                err(f"library {a.get('asset_id')}: pending asset has download")

    # ---- 6. no legacy model codes & path hygiene
    skip_prefixes = ("models/model-id-map.json", "models/licenses/")
    for p in sorted(sc.STUDIO.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in TEXT_SCAN_EXTS:
            continue
        r = p.relative_to(sc.STUDIO).as_posix()
        if r in skip_prefixes or r.startswith(skip_prefixes):
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except Exception:
            continue
        if ALIAS_RE.search(txt):
            err(f"legacy model code in {r}")
    for p in sorted((sc.STUDIO / "themes").rglob("*")):
        r = p.relative_to(sc.STUDIO / "themes").as_posix()
        if BAD_PATH_RE.search(r):
            err(f"theme path has spaces/Chinese punctuation: {r}")
            break
    for a in catalog.get("assets", []):
        for k, v in (a.get("files") or {}).items():
            if isinstance(v, str) and BAD_PATH_RE.search(v):
                err(f"catalog file path dirty: {a.get('asset_id')} {v}")

    # ---- 7. feedback / queue / downloads / projection
    fb_dir = sc.STUDIO / "feedback"
    for rel in ("ledger.jsonl", "candidates", "applied", "README.md"):
        if not (fb_dir / rel).exists():
            err(f"feedback missing {rel}")
    ledger_lines = [l for l in (fb_dir / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()] if (fb_dir / "ledger.jsonl").exists() else []
    if len(ledger_lines) < 4:
        err(f"feedback ledger lines < 4: {len(ledger_lines)}")
    applied_count = len(list((fb_dir / "applied").glob("fb-*.json"))) if (fb_dir / "applied").exists() else 0
    if applied_count < 4:
        err(f"feedback applied files < 4: {applied_count}")
    qs = j(sc.STUDIO / "core" / "queue_state.json")
    if qs.get("schema") != "music-studio-queue-state/v1" or len(qs.get("batches", [])) != 22:
        err("queue_state.json invalid")
    if downloads.get("schema") != "music-studio-downloads/v1":
        err("downloads.json schema invalid")
    for name, info in (downloads.get("files") or {}).items():
        lp = sc.STUDIO / info.get("local_path", "")
        if not lp.exists():
            err(f"bundle file missing: {name}")
            continue
        if lp.stat().st_size != info.get("bytes"):
            err(f"bundle bytes mismatch: {name}")
        if not args.skip_hash and sha256_file(lp) != info.get("sha256"):
            err(f"bundle sha256 mismatch: {name}")
        if not str(info.get("url", "")).startswith("https://github.com/"):
            err(f"bundle url invalid: {name}")
    if not downloads.get("uploaded"):
        warn("downloads.json uploaded=false（本地已打包，等待用户确认上传 GitHub Release）")
    # projection
    proj = sc.STUDIO.parents[1] / "ai-music-studio"
    if not (proj / "data" / "home.json").exists():
        err(f"projection missing: {proj / 'data' / 'home.json'}")
    if len(list((proj / "data" / "themes").glob("*.json"))) != 220:
        err("projected theme details != 220")
    pv = list((proj / "assets" / "studio" / "previews").rglob("*.mp3"))
    if len(pv) < open_cnt:
        err(f"projected preview mp3 count {len(pv)} < open {open_cnt}")
    pr = j(sc.STUDIO / "site-data" / "projection_report.json")
    if pr and not pr.get("ok"):
        err(f"projection_report not ok: {pr.get('errors')}")

    tag = "PASS" if not E else "FAIL"
    print(f"[check_catalog] {tag} errors={len(E)} warnings={len(W)} batch={args.batch}")
    for w in W:
        print("  WARN " + w)
    for e in E[:80]:
        print("  ERROR " + e)
    if E:
        sys.exit(1)


# resolve display names from map values by slug (kept outside main for clarity)
MODEL_MAP_BY_SLUG = {v["slug"]: v["name"] for v in MODEL_MAP.values()}

if __name__ == "__main__":
    main()