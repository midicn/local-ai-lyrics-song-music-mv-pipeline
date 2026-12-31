# -*- coding: utf-8 -*-
"""
migrate_t0.py — T0 存量迁移：旧模型代号 → 模型 slug、旧分类目录 → ASCII slug、补齐 v3 字段。

幂等设计：已迁移的目录/字段会跳过；仅修改 music-studio 内数据与脚本生成的记录文件。
不修改 models/licenses/ 下的许可原文快照，不修改 models/model-id-map.json 历史映射表。
用法：python migrate_t0.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

STUDIO = sc.STUDIO
MODEL_MAP = sc.load_model_id_map()  # alias -> {slug, name}
ALIASES = list(MODEL_MAP.keys())
SLUG_BY_ALIAS = {a: v["slug"] for a, v in MODEL_MAP.items()}
NAME_BY_ALIAS = {a: v["name"] for a, v in MODEL_MAP.items()}
SLUG_BY_NAME = {v["slug"]: v["name"] for v in MODEL_MAP.values()}
NAME_TO_SLUG = {v["name"]: v["slug"] for v in MODEL_MAP.values()}
EXPECTED_SR = {
    "ace-step-1-5-xl-turbo": 48000,
    "minimax-music-3": 44100,
    "ace-music-v1-flash": 48000,
    "stable-audio-3-medium-base": 44100,
}

CATEGORY_MAP = {
    "01-华语流行人声": "01-mandarin-pop",
    "02-欧美及全球流行人声": "02-global-pop",
    "03-摇滚·金属·另类": "03-rock-metal",
    "04-民谣·乡村·唱作": "04-folk-country",
    "05-R&B·Soul·Funk·Disco": "05-rnb-soul-funk",
    "06-Hip-Hop·Rap·都市节拍": "06-hiphop-urban",
    "07-爵士·蓝调·摇摆": "07-jazz-blues",
    "08-古典·管弦·合唱·声乐": "08-classical-orchestral",
    "09-影视配乐·预告片·戏剧": "09-film-score",
    "10-音乐剧·舞台·秀场·舞蹈": "10-musical-stage",
    "11-电子舞曲·俱乐部·节庆电音": "11-dance-edm",
    "12-电子氛围·Synthwave·Chill·实验": "12-electronic-ambient",
    "13-国风·中华传统·戏曲": "13-chinese-traditional",
    "14-东亚·东南亚流行与地域": "14-east-sea-asia",
    "15-欧洲地域与民族": "15-european-ethnic",
    "16-非洲·拉丁·中东·南亚与世界": "16-world-afro-latin",
    "17-儿童·亲子·教育": "17-kids-family",
    "18-商业·品牌·广告·企业": "18-commercial-brand",
    "19-生活·功能·疗愈 BGM": "19-lifestyle-bgm",
    "20-游戏·互动音频": "20-game-interactive",
    "21-短视频·内容平台·播客·直播": "21-shortform-podcast",
    "22-节庆·仪式·人生节点·运动活动": "22-festival-ritual",
}

TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(a) for a in ALIASES) + r")(?![A-Za-z0-9_])")
TEXT_EXTS = {".json", ".jsonl", ".md", ".txt", ".ass", ".py", ".log", ".csv"}
SKIP_REL_PARTS = {
    "models/licenses", "models/model-id-map.json", "models/model-registry.json",
    "models/license-matrix.md", "site-data", "catalog.json", "releases", "previews",
}
SKIP_NAMES = {"README.md", "验收报告.md"}  # 单独重写/重生成


def rel(p: Path) -> str:
    return p.relative_to(STUDIO).as_posix()


def rename_category_dirs(stats):
    themes = STUDIO / "themes"
    for old, new in CATEGORY_MAP.items():
        if old == new: continue
        src = themes / old
        dst = themes / new
        if src.exists() and not dst.exists():
            src.rename(dst)
            stats["renamed_dirs"].append(f"themes/{old} -> themes/{new}")
        elif src.exists() and dst.exists():
            stats["warnings"].append(f"both category dirs exist: {old} / {new}")


def rename_model_paths(stats):
    # theme model dirs, asset cards, workflow jsons, prompt txt, smoke & exports
    for tdir in sorted((STUDIO / "themes").glob("*/*")):
        if not tdir.is_dir():
            continue
        for alias, slug in SLUG_BY_ALIAS.items():
            for base, suffix in ((tdir / "models", ""), (tdir / "asset", ".md")):
                src = base / (alias + suffix)
                dst = base / (slug + suffix)
                if src.exists() and not dst.exists():
                    src.rename(dst)
                    stats["renamed_paths"].append(rel(src) + " -> " + dst.name)
            src = tdir / "tutorial" / f"workflow_{alias}.json"
            dst = tdir / "tutorial" / f"workflow_{slug}.json"
            if src.exists() and not dst.exists():
                src.rename(dst)
                stats["renamed_paths"].append(rel(src))
            src = tdir / "prompts" / f"{alias}.txt"
            dst = tdir / "prompts" / f"{slug}.txt"
            if src.exists() and not dst.exists():
                src.rename(dst)
                stats["renamed_paths"].append(rel(src))
    for root in (STUDIO / "exports" / "music", STUDIO / "smoke"):
        if not root.exists():
            continue
        for alias, slug in SLUG_BY_ALIAS.items():
            for src in list(root.rglob(alias)):
                if src.is_dir():
                    dst = src.with_name(slug)
                    if dst.exists():
                        stats["warnings"].append(f"rename skipped (exists): {src}")
                    else:
                        src.rename(dst)
                        stats["renamed_paths"].append(rel(src))


def replace_prose(text: str, alias_to: str) -> str:
    # 先合并 “旧代号 + 紧随其后的模型全名”，避免出现重复名称
    for alias in ALIASES:
        name = NAME_BY_ALIAS[alias]
        text = re.sub(re.escape(alias) + r"\s+" + re.escape(name), alias_to.get(alias, alias), text)
    return TOKEN_RE.sub(lambda m: alias_to.get(m.group(1), m.group(1)), text)


def transform_text_file(p: Path, stats):
    r = rel(p)
    ext = p.suffix.lower()
    if r in SKIP_REL_PARTS or r.startswith("site-data/") or r.startswith("models/licenses/") or r.startswith("releases/") or r.startswith("previews/"):
        return
    if p.name in SKIP_NAMES and p.parent == STUDIO:
        return
    if r == "core/migrate_t0.py" or p.name == "验收报告.md":
        return
    if ext not in TEXT_EXTS:
        return
    try:
        txt = p.read_text(encoding="utf-8")
    except Exception:
        return
    orig = txt
    # 分类 slug 迁移
    for old, new in CATEGORY_MAP.items():
        if old == new: continue
        txt = txt.replace(old, new)
    if ext in {".json", ".jsonl", ".py", ".log", ".csv"}:
        txt = TOKEN_RE.sub(lambda m: SLUG_BY_ALIAS[m.group(1)], txt)
    elif ext in {".ass", ".md", ".txt"}:
        txt = replace_prose(txt, NAME_BY_ALIAS)
    if txt != orig:
        p.write_text(txt, encoding="utf-8")
        stats["text_files_changed"] += 1


def postprocess_themes(stats):
    tax = sc.load_json(STUDIO / "taxonomy" / "themes.json") or {}
    for entry in tax.get("themes", []):
        tid = entry["id"]
        cat_slug = CATEGORY_MAP.get(entry.get("category_slug"), entry.get("category_slug"))
        entry["category_slug"] = cat_slug
        entry["models"] = [SLUG_BY_ALIAS.get(m, m) for m in entry.get("models", [])]
        rsd = entry.get("release_status_default") or {}
        entry["release_status_default"] = {SLUG_BY_ALIAS.get(k, k): v for k, v in rsd.items()}
        tdir = STUDIO / "themes" / cat_slug / tid
        theme = sc.load_json(tdir / "theme.json")
        if not theme:
            continue
        theme["category_slug"] = cat_slug
        theme["models"] = [SLUG_BY_ALIAS.get(m, m) for m in theme.get("models", [])]
        if theme.get("model_overrides"):
            theme["model_overrides"] = {SLUG_BY_ALIAS.get(k, k): v for k, v in theme["model_overrides"].items()}
        sc.save_json(tdir / "theme.json", theme)

        # recipe 字段补齐/校验
        for slug in theme["models"]:
            mdir = tdir / "models" / slug
            rec = sc.load_json(mdir / "recipe.json")
            if not rec:
                stats["warnings"].append(f"recipe missing: {rel(mdir)}")
                continue
            rec["model_id"] = slug
            rec["model_slug"] = slug
            rec["model_name"] = SLUG_BY_NAME.get(slug, rec.get("model_name"))
            exp = EXPECTED_SR.get(slug)
            raw_sr = (((rec.get("qa") or {}).get("metrics") or {}).get("raw") or {}).get("sample_rate")
            if raw_sr and exp and raw_sr != exp:
                stats["warnings"].append(f"{rel(mdir)} qa raw sr {raw_sr} != expected {exp}")
            if rec.get("native_sample_rate") != exp:
                stats["sr_fixed"].append(f"{rel(mdir)}: {rec.get('native_sample_rate')} -> {exp}")
                rec["native_sample_rate"] = exp
            if rec.get("cfg") is None:
                rec["cfg"] = "n/a"
                stats["sr_fixed"].append(f"{rel(mdir)}: cfg null -> n/a")
            sc.save_json(mdir / "recipe.json", rec)
            wf = sc.load_json(mdir / "workflow.json")
            if wf:
                txt = json.dumps(wf, ensure_ascii=False)
                if TOKEN_RE.search(txt):
                    stats["warnings"].append(f"workflow has alias token: {rel(mdir)}")

        # compare.json / best-pick.json 补齐 v3 字段
        cpath = tdir / "review" / "compare.json"
        bpath = tdir / "review" / "best-pick.json"
        cmpj = sc.load_json(cpath)
        bp = sc.load_json(bpath)
        if cmpj and bp:
            cmpj["category"] = cat_slug
            models = {SLUG_BY_ALIAS.get(k, k): v for k, v in (cmpj.get("models") or {}).items()}
            for k, v in models.items():
                v["model_id"] = k
                v["model_slug"] = k
            cmpj["models"] = models
            ranking = [SLUG_BY_ALIAS.get(x, x) for x in cmpj.get("ranking", [])]
            cmpj["ranking"] = ranking
            rejected = [SLUG_BY_ALIAS.get(x, x) for x in cmpj.get("rejected_models", [])]
            cmpj["rejected_models"] = rejected
            scores = {k: {"total": v.get("total"), "dimensions": v.get("dimensions"),
                          "release_status": v.get("release_status"), "rejected": v.get("rejected")}
                      for k, v in models.items()}
            cmpj["scores"] = scores
            best_slug = bp.get("best_model") or (cmpj.get("best") or {}).get("model_id")
            best_slug = SLUG_BY_ALIAS.get(best_slug, best_slug)

            def pick_obj(slug):
                if not slug or slug not in models:
                    return None
                m = models[slug]
                return {
                    "model_slug": slug, "model_name": m.get("model_name") or SLUG_BY_NAME.get(slug),
                    "total": m.get("total"), "dimensions": m.get("dimensions"),
                    "release_status": m.get("release_status"),
                    "audio": {"master_wav": f"models/{slug}/master.wav", "mp3": f"models/{slug}/music_320k.mp3",
                              "raw_flac": f"models/{slug}/raw.flac"},
                }

            public_slug = None
            for s in ranking:
                m = models.get(s)
                if m and m.get("release_status") == "open" and not m.get("rejected") and m.get("total") is not None:
                    public_slug = s
                    break
            best_pick = pick_obj(best_slug)
            public_pick = pick_obj(public_slug)
            if best_pick:
                best_pick["reason"] = (cmpj.get("best") or {}).get("reason") or bp.get("reason")
            if public_pick:
                public_pick["reason"] = "公开首选（仅在 release_status=open 的合格曲目中排序）"
            cmpj["best"] = best_pick
            cmpj["public_best"] = public_pick
            sc.save_json(cpath, cmpj)

            if bp.get("best_model"):
                bp["best_model"] = best_slug
                bp["model_slug"] = best_slug
                bp["best_pick"] = best_pick
                bp["public_best_pick"] = public_pick
                bp["public_best_model"] = public_slug
                bp["scores"] = scores
                bp["method"] = cmpj.get("method")
                bp["notes"] = ["自动首选仅供参考，建议人工复听确认；公开首选只在 release_status=open 的合格曲目中排序。"]
                bp["audio"] = best_pick["audio"] if best_pick else bp.get("audio")
                sc.save_json(bpath, bp)
        # taxonomy categories file handled separately
    cpath = STUDIO / "taxonomy" / "categories.json"
    cats = sc.load_json(cpath)
    if cats:
        for c in cats.get("categories", []):
            c["slug"] = CATEGORY_MAP.get(c.get("slug"), c.get("slug"))
            if "default_models_vocal" in c:
                c["default_models_vocal"] = [SLUG_BY_ALIAS.get(x, x) for x in c["default_models_vocal"]]
            if "default_models_instrumental" in c:
                c["default_models_instrumental"] = [SLUG_BY_ALIAS.get(x, x) for x in c["default_models_instrumental"]]
        sc.save_json(cpath, cats)
    # taxonomy themes file was mutated on disk text; reload after edits above and save cleaned
    sc.save_json(STUDIO / "taxonomy" / "themes.json", tax)


def main():
    stats = {"renamed_dirs": [], "renamed_paths": [], "text_files_changed": 0, "sr_fixed": [], "warnings": []}
    rename_category_dirs(stats)
    rename_model_paths(stats)
    for p in sorted(STUDIO.rglob("*")):
        if p.is_file():
            transform_text_file(p, stats)
    postprocess_themes(stats)
    report = {"migrated_at": sc.now_iso(), "stats": stats}
    sc.save_json(STUDIO / "models" / "t0-migration-report.json", report)
    print(json.dumps({"renamed_dirs": len(stats["renamed_dirs"]), "renamed_paths": len(stats["renamed_paths"]),
                      "text_files_changed": stats["text_files_changed"], "sr_fixed": stats["sr_fixed"],
                      "warnings": stats["warnings"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()