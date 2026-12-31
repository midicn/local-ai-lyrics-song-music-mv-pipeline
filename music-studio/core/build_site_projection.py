# -*- coding: utf-8 -*-
"""
build_site_projection.py — 将 music-studio 的 site-data v2 与预览资产投影到
C:\\Users\\lingyan\\Desktop\\midicn\\content\\ai-music-studio\\{data,assets\\studio\\previews}。

只做本地生成（不发布、不 push、不创建 KB 站壳）。内置断言不通过会非零退出。
用法：python build_site_projection.py [--dest <path>]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc
import build_studio_workspace_data as wsdata
import build_crosslinks

DEFAULT_DEST = sc.STUDIO.parents[1] / "ai-music-studio"
MODEL_MAP = sc.load_model_id_map()
ALIAS_RE = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(a) for a in MODEL_MAP) + r")(?![A-Za-z0-9_])")
BAD_PATH_RE = re.compile(r"[\s\u4e00-\u9fff·，。、；：！？（）【】《》“”‘’]")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def fail(msg, errors):
    errors.append(msg)
    print("[projection][FAIL] " + msg, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    args = ap.parse_args()
    dest = Path(args.dest)
    sd = sc.STUDIO / "site-data"
    errors = []

    # ---- copy data
    data_dir = dest / "data"
    themes_dest = data_dir / "themes"
    data_dir.mkdir(parents=True, exist_ok=True)
    if themes_dest.exists():
        shutil.rmtree(themes_dest)
    themes_dest.mkdir(parents=True, exist_ok=True)
    root_files = ["home.json", "library.json", "tutorials.json", "mvs.json", "themes_index.json",
                  "licenses.json", "downloads.json"]
    for name in root_files:
        src = sd / name
        if not src.exists():
            fail(f"missing site-data/{name}", errors)
            continue
        shutil.copy2(src, data_dir / name)
    for src in sorted((sd / "themes").glob("*.json")):
        shutil.copy2(src, themes_dest / src.name)

    # ---- copy previews
    prev_src = sc.STUDIO / "previews"
    prev_dst = dest / "assets" / "studio" / "previews"
    if prev_dst.exists():
        shutil.rmtree(prev_dst)
    prev_dst.mkdir(parents=True, exist_ok=True)
    preview_count = 0
    for p in sorted(prev_src.rglob("*")):
        if p.is_file():
            r = p.relative_to(prev_src)
            out = prev_dst / r
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)
            preview_count += 1

    # ---- pipeline / workbench schema / demo projects (derived from the copied data)
    wsdata.generate(data_dir, errors)

    # ---- crosslinks: AI 学院 <-> Studio 链接契约（未写文章为 null）
    ai_dir = sc.STUDIO.parents[2] / "content" / "ai-music-production" / "ai"
    crosslinks = build_crosslinks.build(data_dir, ai_dir)
    cl_text = json.dumps(crosslinks, ensure_ascii=False, indent=2) + "\n"
    (data_dir / "crosslinks.json").write_text(cl_text, encoding="utf-8")
    (sd / "crosslinks.json").write_text(cl_text, encoding="utf-8")

    # ---- load + assertions
    home = load(data_dir / "home.json")
    lib = load(data_dir / "library.json")
    idx = load(data_dir / "themes_index.json")
    mvs = load(data_dir / "mvs.json")
    tutorials = load(data_dir / "tutorials.json")
    licenses = load(data_dir / "licenses.json")
    downloads = load(data_dir / "downloads.json")
    registry = load(sc.MODELS_JSON)

    model_slugs = [m["id"] for m in registry["models"]]
    if len(model_slugs) != 4 or len(set(model_slugs)) != 4:
        fail(f"registry model slugs invalid: {model_slugs}", errors)
    if any(MODEL_MAP[a]["slug"] != MODEL_MAP[a]["slug"].lower() for a in MODEL_MAP):
        fail("slug not lowercase", errors)

    for name, obj in [("home", home), ("library", lib), ("themes_index", idx), ("mvs", mvs),
                      ("tutorials", tutorials), ("licenses", licenses), ("downloads", downloads)]:
        if obj.get("schema") not in ("music-studio-site-data/v2", "music-studio-downloads/v1"):
            fail(f"{name}.json schema mismatch: {obj.get('schema')}", errors)

    # 220 themes & detail files
    if idx.get("count") != 220 or len(idx.get("themes", [])) != 220:
        fail(f"themes_index count != 220: {idx.get('count')}", errors)
    detail_files = list(themes_dest.glob("*.json"))
    if len(detail_files) != 220:
        fail(f"theme detail files != 220: {len(detail_files)}", errors)
    published = []
    all_tracks = []
    for p in detail_files:
        d = load(p)
        if d.get("published"):
            published.append(d)
            all_tracks.extend(d.get("tracks", []))
    if len(published) != 10:
        fail(f"published themes != 10: {len(published)}", errors)
    if len(all_tracks) != 36:
        fail(f"tracks total != 36: {len(all_tracks)}", errors)
    if len(lib.get("assets", [])) != 36:
        fail(f"library assets != 36: {len(lib.get('assets', []))}", errors)
    if len(mvs.get("mvs", [])) != 10:
        fail(f"mvs != 10: {len(mvs.get('mvs', []))}", errors)
    c = home.get("counts", {})
    if c.get("themes_total") != 220 or c.get("themes_published") != 10 or c.get("tracks_total") != 36 or c.get("mvs") != 10:
        fail(f"home counts mismatch: {c}", errors)
    if c.get("tracks_open") != 25 or c.get("tracks_pending_review") != 11:
        fail(f"open/pending counts mismatch: {c}", errors)
    if c.get("tracks_passed") != 36:
        fail(f"tracks_passed != 36: {c.get('tracks_passed')}", errors)

    # per theme checks
    dl_files = downloads.get("files", {})
    for d in published:
        tid = d["theme_id"]
        slugs = [t["model_slug"] for t in d["tracks"]]
        if d["vocal"] and any(s == "stable-audio-3-medium-base" for s in slugs):
            fail(f"{tid}: vocal theme contains stable-audio-3-medium-base", errors)
        exp_n = 3 if d["vocal"] else 4
        if len(slugs) != exp_n:
            fail(f"{tid}: expected {exp_n} tracks, got {len(slugs)}", errors)
        if not d.get("best_pick") or not d.get("best_pick_slug"):
            fail(f"{tid}: best_pick missing", errors)
        pub = d.get("public_best_pick")
        if not pub or not pub.get("model_slug"):
            fail(f"{tid}: public_best_pick missing", errors)
        elif pub.get("release_status") != "open":
            fail(f"{tid}: public_best_pick is not open", errors)
        for t in d["tracks"]:
            slug = t["model_slug"]
            if slug not in model_slugs:
                fail(f"{tid}/{slug}: unknown model slug", errors)
            if t.get("model_id") != slug:
                fail(f"{tid}/{slug}: model_id mismatch", errors)
            lic = t.get("license") or {}
            for k in ("name", "commercial_use", "attribution", "source_url"):
                if not lic.get(k):
                    fail(f"{tid}/{slug}: license.{k} empty", errors)
            if t["release_status"] == "pending_review" and t.get("download") is not None:
                fail(f"{tid}/{slug}: pending_review must not expose download", errors)
            if t["release_status"] == "open" and t.get("qa_status") == "pass":
                if not t.get("download"):
                    fail(f"{tid}/{slug}: open track missing download ref", errors)
                else:
                    bundle = t["download"].get("bundle")
                    if bundle not in dl_files:
                        fail(f"{tid}/{slug}: bundle {bundle} not in downloads.json", errors)
                pv = t.get("preview")
                if not pv:
                    fail(f"{tid}/{slug}: open track missing preview", errors)
                else:
                    p = dest / pv
                    if not p.exists():
                        fail(f"{tid}/{slug}: preview file missing {p}", errors)
                    elif p.stat().st_size > 600 * 1024:
                        fail(f"{tid}/{slug}: preview too large {p.stat().st_size}", errors)
            for fk in ("master", "mp3", "flac", "recipe", "workflow"):
                v = (t.get("files") or {}).get(fk)
                if v and BAD_PATH_RE.search(v):
                    fail(f"{tid}/{slug}: file path has spaces/Chinese punctuation: {v}", errors)

    # model tokens: no legacy aliases anywhere in projected JSON/paths
    for p in sorted(data_dir.rglob("*.json")):
        txt = p.read_text(encoding="utf-8")
        if ALIAS_RE.search(txt):
            fail(f"legacy model code found in {p.relative_to(dest)}", errors)
    # path hygiene for all theme dirs & model-related dirs (ASCII slugs only)
    for p in sorted((sc.STUDIO / "themes").rglob("*")):
        r = p.relative_to(sc.STUDIO / "themes").as_posix()
        if BAD_PATH_RE.search(r):
            fail(f"theme path has spaces/Chinese punctuation: {r}", errors)
            break
    # file size limits
    big_themes = [(p.name, p.stat().st_size) for p in detail_files if p.stat().st_size > 40 * 1024]
    if big_themes:
        fail(f"theme detail JSON > 40KB: {big_themes[:3]}", errors)
    if (data_dir / "library.json").stat().st_size > 4 * 1024 * 1024:
        fail("library.json > 4MB", errors)
    # download bundle files present locally
    for name, info in dl_files.items():
        local = sc.STUDIO / info.get("local_path", "")
        if not local.exists():
            fail(f"download bundle missing locally: {name}", errors)
        if not info.get("url", "").startswith("https://github.com/"):
            fail(f"download bundle url invalid: {name}", errors)

    report = {
        "projected_at": sc.now_iso(), "dest": str(dest),
        "copied": {"data_files": len(list(data_dir.rglob("*.json"))), "preview_assets": preview_count,
                   "theme_details": len(detail_files)},
        "counts": c,
        "downloads_status": downloads.get("status"),
        "downloads_uploaded": downloads.get("uploaded"),
        "errors": errors[:50],
        "ok": not errors,
    }
    (sd / "projection_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if errors:
        print(f"[projection] FAILED with {len(errors)} errors", flush=True)
        sys.exit(1)
    print(f"[projection] OK -> {dest} | json={report['copied']['data_files']} previews={preview_count} "
          f"| downloads uploaded={downloads.get('uploaded')} ({downloads.get('status')})", flush=True)


if __name__ == "__main__":
    main()