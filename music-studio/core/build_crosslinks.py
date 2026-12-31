# -*- coding: utf-8 -*-
"""build_crosslinks.py — 生成 AI 学院 ↔ Studio 工坊链接契约 crosslinks.json。

输入：投影后的 data/（licenses/home/themes_index/pipelines/library）与 AI 学院
      studio 栏目源文件（用于判断文章是否已上线，未写的文章保持 null）。
输出：site-data/crosslinks.json 与 content/ai-music-studio/data/crosslinks.json。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

AI_HOST = "https://ai.midicn.com"
STUDIO_HOST = "https://studio.midicn.com"
AI_ARTICLE_BASE = "studio"

TOPIC_PATHS = {
    "start-here": "learn/00-start-here",
    "models-license": "learn/l01-models-and-license",
    "first-song": "learn/l02-first-song-workbench",
    "prompt-seed": "learn/l03-prompt-and-seed",
    "local-deploy": "learn/l04-local-deploy",
    "api-byok": "learn/l05-api-byok",
    "compare-master": "learn/l06-compare-and-master",
    "make-mv": "learn/l07-make-a-mv",
    "license": "license-and-use",
    "how-it-works": "how-it-works",
    "fixes-mv-lyric": "fixes/mv-lyric-sync",
    "updates": "updates",
    "pipelines-vocal-pop": "pipelines/vocal-pop-48s",
}
TOPIC_STUDIO = {
    "start-here": "https://studio.midicn.com/workbench/?demo=demo-1-01",
    "models-license": "https://studio.midicn.com/library.html",
    "first-song": "https://studio.midicn.com/workbench/?theme=1-01",
    "prompt-seed": "https://studio.midicn.com/pipelines/",
    "local-deploy": "https://studio.midicn.com/deploy/",
    "api-byok": "https://studio.midicn.com/workbench/?panel=model",
    "compare-master": "https://studio.midicn.com/theme.html?id=1-01",
    "make-mv": "https://studio.midicn.com/workbench/?demo=demo-1-01",
    "license": "https://studio.midicn.com/license.html",
    "how-it-works": "https://studio.midicn.com/about.html",
    "fixes-mv-lyric": "https://studio.midicn.com/tutorials.html",
    "updates": "https://studio.midicn.com/about.html",
    "pipelines-vocal-pop": "https://studio.midicn.com/pipelines/",
}


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def article_url(ai_dir: Path, rel: str):
    """rel 形如 models/model-xxx 或 pipelines/vocal-pop-48s；文件不存在返回 None。"""
    md = ai_dir / "studio" / (rel + ".md")
    if not md.is_file():
        return None
    return "%s/%s/%s/" % (AI_HOST, AI_ARTICLE_BASE, rel)


def build(data_dir: Path, ai_dir: Path) -> dict:
    data_dir = Path(data_dir)
    ai_dir = Path(ai_dir)
    licenses = load_json(data_dir / "licenses.json")
    themes_idx = load_json(data_dir / "themes_index.json")
    pipelines = load_json(data_dir / "pipelines.json")
    home = load_json(data_dir / "home.json")

    models = {}
    for m in licenses.get("models", []):
        slug = m["slug"]
        models[slug] = {
            "name": m.get("name") or slug,
            "article": article_url(ai_dir, "models/model-" + slug),
            "library_filter": "%s/library.html?model=%s" % (STUDIO_HOST, slug),
            "workbench_try": "%s/workbench/?model=%s" % (STUDIO_HOST, slug),
            "license": "%s/license.html#%s" % (STUDIO_HOST, slug),
        }

    themes = {}
    for th in themes_idx.get("themes", []):
        tid = th.get("id")
        if not tid or not th.get("published"):
            # 规划中的主题只给出工坊入口，不制造并不存在的详情对比页
            if tid:
                themes[tid] = {
                    "published": False,
                    "article": None,
                    "studio_url": None,
                    "workbench_url": "%s/workbench/?theme=%s" % (STUDIO_HOST, tid),
                }
            continue
        themes[tid] = {
            "published": True,
            "title": th.get("title") or "",
            "article": article_url(ai_dir, "theme-" + tid),
            "studio_url": "%s/theme.html?id=%s" % (STUDIO_HOST, tid),
            "workbench_url": "%s/workbench/?theme=%s" % (STUDIO_HOST, tid),
        }

    pls = {}
    rows = pipelines.get("pipelines") or pipelines.get("items") or pipelines
    for pl in rows:
        pid = pl.get("id")
        if not pid:
            continue
        pls[pid] = {
            "title": pl.get("title") or pid,
            "article": article_url(ai_dir, "pipelines/" + pid),
            "studio_url": "%s/pipelines/#%s" % (STUDIO_HOST, pid),
            "workbench_url": "%s/workbench/?pipeline=%s" % (STUDIO_HOST, pid),
        }

    topics = {}
    for key, rel in TOPIC_PATHS.items():
        topics[key] = {
            "article": article_url(ai_dir, rel),
            "studio_url": TOPIC_STUDIO.get(key),
        }

    return {
        "version": 1,
        "generated_by": "music-studio/core/build_crosslinks.py",
        "source_counts": {
            "models": len(models),
            "themes_published": sum(1 for x in themes.values() if x.get("published")),
            "themes_total": len(themes),
            "pipelines": len(pls),
        },
        "models": models,
        "themes": themes,
        "pipelines": pls,
        "topics": topics,
    }


def main():
    ap = argparse.ArgumentParser(description="Build crosslinks.json for AI academy + Studio.")
    ap.add_argument("--data-dir", default=str(sc.STUDIO.parents[2] / "content" / "ai-music-studio" / "data"))
    ap.add_argument("--ai-dir", default=str(sc.STUDIO.parents[2] / "content" / "ai-music-production" / "ai"))
    ap.add_argument("--out", default=str(sc.STUDIO / "site-data" / "crosslinks.json"))
    args = ap.parse_args()
    data_dir = Path(args.data_dir)
    payload = build(data_dir, Path(args.ai_dir))
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    if data_dir.is_dir():
        (data_dir / "crosslinks.json").write_text(text, encoding="utf-8")
    print("[crosslinks] OK -> %s | models=%d themes=%d/%d pipelines=%d topics=%d" % (
        out, payload["source_counts"]["models"], payload["source_counts"]["themes_published"],
        payload["source_counts"]["themes_total"], payload["source_counts"]["pipelines"],
        len(payload["topics"])), flush=True)


if __name__ == "__main__":
    main()
