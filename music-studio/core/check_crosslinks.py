# -*- coding: utf-8 -*-
"""check_crosslinks.py — 发布前校验 AI 学院 ↔ Studio 工坊链接契约。

校验项：
1. crosslinks.json 覆盖 4 个模型、5 条管线、全部已发布主题；
2. 所有非空 article 都对应 AI 学院 studio 源文件；未写文章必须为 null（禁止伪造链接）；
3. Studio 链接属于允许的 10 个路由，深链参数在白名单内；
4. 每个已发布主题/模型/管线至少有一个指向 studio.midicn.com 的入口。
失败返回码 1；通过时打印一行摘要。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

ALLOWED_ROUTES = {
    "/", "/index.html", "/theme.html", "/library.html", "/pipelines/", "/pipelines/index.html",
    "/workbench/", "/workbench/index.html", "/deploy/", "/deploy/index.html",
    "/tutorials.html", "/license.html", "/about.html", "/404.html",
}
ALLOWED_QUERY = {"theme", "model", "pipeline", "panel", "import", "demo", "id", "asset", "mv"}
AI_ARTICLE_PREFIX = "https://ai.midicn.com/studio/"


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check(link_path: Path, data_dir: Path, ai_dir: Path) -> list:
    errors = []
    try:
        link = load_json(link_path)
    except (OSError, ValueError) as exc:
        return ["crosslinks 无法读取: %s" % exc]
    if link.get("version") != 1:
        errors.append("crosslinks.version 必须为 1")

    licenses = load_json(data_dir / "licenses.json")
    themes_idx = load_json(data_dir / "themes_index.json")
    pipelines = load_json(data_dir / "pipelines.json")
    model_slugs = [m["slug"] for m in licenses.get("models", [])]
    published = [t["id"] for t in themes_idx.get("themes", []) if t.get("published")]
    pls = pipelines.get("pipelines") or pipelines.get("items") or pipelines
    pipeline_ids = [p.get("id") for p in pls if p.get("id")]

    def check_article(url, label):
        if url is None:
            return
        if not isinstance(url, str) or not url.startswith(AI_ARTICLE_PREFIX):
            errors.append("%s：article 链接不在 AI 学院 studio 栏目下: %r" % (label, url))
            return
        rel = url[len(AI_ARTICLE_PREFIX):].strip("/")
        md = ai_dir / "studio" / (rel + ".md")
        if not md.is_file():
            errors.append("%s：article 指向不存在的源文件 %s" % (label, md))

    def check_studio(url, label):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != "studio.midicn.com":
            errors.append("%s：studio 链接主机不是 studio.midicn.com: %s" % (label, url))
            return
        route = parsed.path or "/"
        if route not in ALLOWED_ROUTES:
            errors.append("%s：studio 路由未登记: %s" % (label, route))
        for key in parse_qs(parsed.query):
            if key not in ALLOWED_QUERY:
                errors.append("%s：深链参数不在白名单: %s" % (label, key))

    models = link.get("models") or {}
    for slug in model_slugs:
        row = models.get(slug)
        if not row:
            errors.append("缺少模型 crosslink: %s" % slug)
            continue
        check_article(row.get("article"), "model/%s" % slug)
        if not row.get("library_filter"):
            errors.append("model/%s 缺 library_filter" % slug)
        else:
            check_studio(row["library_filter"], "model/%s.library_filter" % slug)
        check_studio(row.get("workbench_try") or "", "model/%s.workbench_try" % slug)

    themes = link.get("themes") or {}
    for tid in published:
        row = themes.get(tid)
        if not row:
            errors.append("缺少已发布主题 crosslink: %s" % tid)
            continue
        check_article(row.get("article"), "theme/%s" % tid)
        for field in ("studio_url", "workbench_url"):
            if not row.get(field):
                errors.append("theme/%s 缺 %s" % (tid, field))
            else:
                check_studio(row[field], "theme/%s.%s" % (tid, field))

    pl_map = link.get("pipelines") or {}
    for pid in pipeline_ids:
        row = pl_map.get(pid)
        if not row:
            errors.append("缺少管线 crosslink: %s" % pid)
            continue
        check_article(row.get("article"), "pipeline/%s" % pid)
        for field in ("studio_url", "workbench_url"):
            if not row.get(field):
                errors.append("pipeline/%s 缺 %s" % (pid, field))
            else:
                check_studio(row[field], "pipeline/%s.%s" % (pid, field))

    for key, row in (link.get("topics") or {}).items():
        check_article(row.get("article"), "topic/%s" % key)
        if not row.get("studio_url"):
            errors.append("topic/%s 缺 studio_url" % key)
        else:
            check_studio(row["studio_url"], "topic/%s.studio_url" % key)

    # 至少一个已写文章 —— 防止“全套 null 也算通过”
    written = [u for sec in (models, themes, pl_map) for row in sec.values()
               for u in [row.get("article")] if u]
    if not written:
        errors.append("crosslinks 没有任何已写 article，疑似未接线")
    return errors


def main():
    root = sc.STUDIO.parents[2]
    ap = argparse.ArgumentParser(description="Validate crosslinks.json.")
    ap.add_argument("--links", default=str(root / "content" / "ai-music-studio" / "data" / "crosslinks.json"))
    ap.add_argument("--data-dir", default=str(root / "content" / "ai-music-studio" / "data"))
    ap.add_argument("--ai-dir", default=str(root / "content" / "ai-music-production" / "ai"))
    args = ap.parse_args()
    errors = check(Path(args.links), Path(args.data_dir), Path(args.ai_dir))
    if errors:
        print("[crosslinks][FAIL] %d error(s)" % len(errors), flush=True)
        for e in errors:
            print("  - " + e, flush=True)
        sys.exit(1)
    link = load_json(Path(args.links))
    sc_ = link.get("source_counts", {})
    print("[crosslinks][OK] models=%s themes=%s/%s pipelines=%s topics=%s" % (
        sc_.get("models"), sc_.get("themes_published"), sc_.get("themes_total"),
        sc_.get("pipelines"), len(link.get("topics") or {})), flush=True)


if __name__ == "__main__":
    main()
