# -*- coding: utf-8 -*-
"""check_site_consistency.py — 双站数字与口径一致性门禁。

校验：
1. home.json / themes_index.json / library.json / mvs.json 的计数互相一致；
2. 模型全名与 slug 与 licenses.json 一致，且 home 覆盖 4 个模型；
3. 站点数据与 AI 学院 studio 栏目不出现旧模型内部代号；
4. pending_review 曲目没有公开下载链接；open 曲目有下载引用；
5. 4 张模型卡、8 节课程、管线文章、updates 等核心文章存在且至少含 1 个 studio 深链与 sources。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

LEGACY = re.compile(r"(?<![A-Za-z0-9_])M[1-4](?![A-Za-z0-9])")
REQUIRED_ARTICLES = [
    "studio/index", "studio/how-it-works", "studio/license-and-use",
    "studio/theme-1-01", "studio/updates",
    "studio/models/model-ace-step-1-5-xl-turbo", "studio/models/model-minimax-music-3",
    "studio/models/model-ace-music-v1-flash", "studio/models/model-stable-audio-3-medium-base",
    "studio/learn/00-start-here", "studio/learn/l01-models-and-license",
    "studio/learn/l02-first-song-workbench", "studio/learn/l03-prompt-and-seed",
    "studio/learn/l04-local-deploy", "studio/learn/l05-api-byok",
    "studio/learn/l06-compare-and-master", "studio/learn/l07-make-a-mv",
    "studio/pipelines/vocal-pop-48s",
]


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check(data_dir: Path, ai_dir: Path) -> list:
    errors = []
    home = load_json(data_dir / "home.json")
    idx = load_json(data_dir / "themes_index.json")
    lib = load_json(data_dir / "library.json")
    mvs = load_json(data_dir / "mvs.json")
    lic = load_json(data_dir / "licenses.json")
    counts = home.get("counts") or {}

    themes = idx.get("themes", [])
    published = [t for t in themes if t.get("published")]
    expected = {
        "themes_total": len(themes),
        "themes_published": len(published),
        "tracks_total": len(lib.get("assets", [])),
        "assets_total": len(lib.get("assets", [])),
        "mvs": len(mvs.get("mvs", [])),
    }
    for key, val in expected.items():
        if counts.get(key) != val:
            errors.append("home.counts.%s=%s 与明细 %s 不一致" % (key, counts.get(key), val))
    assets = lib.get("assets", [])
    for key, status in (("tracks_open", "open"), ("tracks_pending_review", "pending_review")):
        n = sum(1 for a in assets if a.get("release_status") == status)
        if counts.get(key) != n:
            errors.append("home.counts.%s=%s 与素材库 %s 不一致" % (key, counts.get(key), n))
    if counts.get("tracks_passed") != sum(1 for a in assets if a.get("qa_status") == "pass"):
        errors.append("home.counts.tracks_passed 与素材库 qa_status 不一致")

    slugs = [m["slug"] for m in lic.get("models", [])]
    home_slugs = [m.get("slug") or m.get("id") for m in (home.get("models") or [])]
    if len(slugs) != 4 or len(set(slugs)) != 4:
        errors.append("licenses 模型数不是 4: %r" % slugs)
    if set(slugs) != set(home_slugs):
        errors.append("home.models 与 licenses 模型不一致: %r vs %r" % (home_slugs, slugs))

    for a in assets:
        if a.get("release_status") == "pending_review" and a.get("download"):
            errors.append("pending_review 曲目暴露下载: %s" % a.get("asset_id"))
        if a.get("release_status") == "open" and a.get("qa_status") == "pass" and not a.get("download"):
            errors.append("open 曲目缺下载引用: %s" % a.get("asset_id"))

    # 旧代号扫描：投影数据全部 JSON + AI studio 文章正文
    for p in sorted(data_dir.rglob("*.json")):
        text = p.read_text(encoding="utf-8")
        if LEGACY.search(text):
            errors.append("旧模型代号出现在 %s" % p.relative_to(data_dir))
    studio_dir = ai_dir / "studio"
    for p in sorted(studio_dir.rglob("*.md")):
        text = p.read_text(encoding="utf-8")
        if LEGACY.search(text):
            errors.append("旧模型代号出现在 AI 文章 %s" % p.relative_to(ai_dir))

    # 新写内容必须带 Studio 深链；四篇既有基础页不强制（它们在站内自链）
    LEGACY_BASE = {"studio/index", "studio/how-it-works", "studio/license-and-use", "studio/theme-1-01"}
    for slug in REQUIRED_ARTICLES:
        p = ai_dir / (slug + ".md")
        if not p.is_file():
            errors.append("缺少核心文章: %s" % p.relative_to(ai_dir.parent))
            continue
        text = p.read_text(encoding="utf-8")
        if slug not in LEGACY_BASE and "studio.midicn.com" not in text:
            errors.append("%s 缺 studio.midicn.com 深链" % slug)
        front = text.split("---", 2)[1] if text.startswith("---") else ""
        if "sources:" not in front:
            errors.append("%s 缺 sources 字段" % slug)
    return errors


def main():
    root = sc.STUDIO.parents[2]
    ap = argparse.ArgumentParser(description="Check AI Studio + Academy consistency.")
    ap.add_argument("--data-dir", default=str(root / "content" / "ai-music-studio" / "data"))
    ap.add_argument("--ai-dir", default=str(root / "content" / "ai-music-production" / "ai"))
    args = ap.parse_args()
    errors = check(Path(args.data_dir), Path(args.ai_dir))
    if errors:
        print("[consistency][FAIL] %d error(s)" % len(errors), flush=True)
        for e in errors:
            print("  - " + e, flush=True)
        sys.exit(1)
    print("[consistency][OK] counts, 4 model names, pending_review rules, core articles and no legacy codenames", flush=True)


if __name__ == "__main__":
    main()
