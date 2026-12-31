# -*- coding: utf-8 -*-
"""write_report.py — 由 summary.json / catalog.json / 各主题记录生成《第 1 批验收报告》。
用法：python write_report.py [--batch batch-01]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from studio_common import STUDIO, load_json, now_iso

DIM_CN = [("fit", "贴合"), ("arrangement", "编曲"), ("vocal_or_melody", "人声/旋律"), ("dynamics", "动态情绪"), ("flaw_control", "瑕疵")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="batch-01")
    a = ap.parse_args()
    bdir = STUDIO / "batches" / a.batch
    summ = load_json(bdir / "summary.json")
    cat = load_json(STUDIO / "catalog.json")
    reg = load_json(STUDIO / "models" / "model-registry.json")
    plan = load_json(bdir / "plan.json")

    rows = summ["rows"]
    # MV 记录时长
    mv_sec = {}; kf_sec = {}; shot_sec = {}
    for r in rows:
        tid = r["theme_id"]
        mvd = None
        for p in (STUDIO / "themes").glob(f"*/{tid}/mv"):
            mvd = p
        if mvd:
            kf = [json.loads(l) for l in (mvd / "records" / "keyframes.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()] if (mvd / "records" / "keyframes.jsonl").exists() else []
            sh = [json.loads(l) for l in (mvd / "records" / "shots.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()] if (mvd / "records" / "shots.jsonl").exists() else []
            # 每个 shot 可能多次记录，取最后一次 ok
            last_ok = {}
            for x in kf:
                if x.get("status") == "ok":
                    last_ok[x["shot"]] = x.get("seconds", 0)
            kf_sec[tid] = round(sum(last_ok.values()), 1)
            last_ok = {}
            for x in sh:
                if x.get("status") == "ok":
                    last_ok[x["shot"]] = x.get("seconds", 0)
            shot_sec[tid] = round(sum(last_ok.values()), 1)

    lines = []
    A = lines.append
    A(f"# 第 1 批验收报告 · AI 音乐工坊与教学管线（{a.batch} · 混合试点）")
    A("")
    A(f"- 生成时间：{now_iso()}")
    A(f"- 批次：`{a.batch}`（混合试点 10 主题：4 人声 ×3 + 6 器乐 ×4 = 36 条模型级曲目 + 10 支最佳配示范 MV）")
    A("- 规划：`AI音乐工坊与教学管线总规划-v3.md`；网站互通方案：`AI音乐工坊-融入midicn网站方案-v1.md`、`AI音乐双站一体化总方案-v1.md`；交接：`_local_handoff/新AI交接文档-AI音乐工坊-v1.md`")
    A("- 数据源：`music-studio/catalog.json`、`music-studio/batches/batch-01/summary.json`、各主题 `review/`、`mv/`、`models/`")
    A("")
    A("## 1. 结论摘要")
    A("")
    A("| 指标 | 结果 |")
    A("|---|---|")
    A(f"| 主题 | {summ['themes']} / 10 |")
    A(f"| 模型级曲目 | {summ['tracks']} 条（人声 12 + 器乐 24） |")
    A(f"| 客观 QA 通过 | **{summ['tracks_pass']} / {summ['tracks']}**（rejected {summ['tracks_failed']}） |")
    A(f"| 发布状态 pending_review（ACE Music V1 Flash） | {summ['tracks_pending_review']} 条曲目（ace-music-v1-flash 产出全部挂起公开下载） |")
    A(f"| 最佳配 MV | **{summ['mvs_pass']} / 10** 通过成片 QA |")
    A(f"| 音频生成总耗时（模型推理墙钟） | {summ['sum_elapsed_s']} s ≈ {summ['sum_elapsed_s']/60:.1f} 分钟 |")
    A(f"| MV 关键帧+视频生成耗时 | 关键帧 {sum(kf_sec.values())/60:.1f} 分钟；视频镜头 {sum(shot_sec.values())/60:.1f} 分钟 |")
    A("| 对外口径 | 模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权 |")
    A("")
    if summ["tracks_pass"] == summ["tracks"] and summ["mvs_pass"] == summ["themes"]:
        concl = (f"第 1 批 {summ['themes']} 主题 {summ['tracks']} 条曲目全部通过客观 QA，{summ['themes']} 支最佳配示范 MV 全部通过成片 QA；"
                 "曲目、对比卡、素材卡、许可卡、复现教程、MV、`catalog.json` 与 `site-data/` 已就绪，按约定停在此处等确认后进入第 2 批。")
    else:
        concl = (f"第 1 批 {summ['themes']} 主题 {summ['tracks']} 条曲目通过客观 QA {summ['tracks_pass']} 条；"
                 f"最佳配 MV 通过 {summ['mvs_pass']}/{summ['themes']}（其余见 §6）。交付物持续更新中，最终版本以生成时间为准。")
    A(f"**一句话结论**：{concl}")
    A("")
    A("> 评审说明：本批次没有人工试听环节，S4 五维评分为**可复现的声学代理指标自动评审**（方法见 §5），"
      "用于筛出异常与给出排序参考；`best-pick` 为“自动评审首选”，**定稿或对外重点推荐前建议人工复听**。")
    A("")
    A("## 2. 交付物与路径（均在 `music-studio/` 内）")
    A("")
    A("| 交付物 | 位置 |")
    A("|---|---|")
    A("| 主题卡 / 歌词 / 提示词 | `themes/<大类>/<tid>/{theme.json, lyrics/lyrics.txt, prompts/master.md, prompts/ace-step-1-5-xl-turbo..stable-audio-3-medium-base.txt}` |")
    A("| 模型级曲目（36 首） | `themes/<category-slug>/<tid>/models/<model-slug>/{raw.flac, master.wav, music_320k.mp3, recipe.json, workflow.json}` |")
    A("| 对比卡 / 最佳选择 | `themes/<大类>/<tid>/review/{compare.json, compare.md, best-pick.json}` |")
    A("| 素材卡 / 许可卡 | `themes/<大类>/<tid>/asset/{ace-step-1-5-xl-turbo..stable-audio-3-medium-base.md, license-card.md}` |")
    A("| 复现教程 / 工作流 JSON | `themes/<category-slug>/<tid>/tutorial/{README.md, workflow_<model-slug>.json}` |")
    A("| 最佳配 MV | `themes/<大类>/<tid>/mv/final/{<tid>_mv.mp4, cover.jpg, storyboard.jpg}` + `mv/{storyboard.md, license-card.md, qa.json, subs.ass}` |")
    A("| 唯一数据源 | `catalog.json`（220 主题、36 曲素材、10 MV、10 教程、筛选词表） |")
    A("| 站点数据 | `site-data/{home.json, library.json, tutorials.json, mvs.json, themes_index.json, themes/<tid>.json}`；本地可视化预览页 `site-data/preview.html`（浏览器打开即可试听/看 MV） |")
    A("| 可下载导出 | `exports/music/<tid>/<M>/music_320k.mp3`（仅 `release_status=open` 且 QA 通过；ace-music-v1-flash 不导出） |")
    A("| 分类与批次 | `taxonomy/{categories.json, themes.json, tag-vocabulary.json}`、`batches/plan.json`、`batches/batch-01/plan.json` |")
    A("| 模型登记与许可快照 | `models/{model-registry.json, license-matrix.md, licenses/}` |")
    A("| 说明文档 | `README.md`、`batches/batch-01/验收报告.md`（本文件） |")
    A("")
    A("## 3. 环境与模型池")
    A("")
    A("| 项 | 值 |")
    A("|---|---|")
    A("| 硬件 / 系统 | RTX 5090 Laptop 24 GB · Windows · 本地执行 |")
    A("| ComfyUI | v0.50.0 `http://127.0.0.1:8188` |")
    A("| Python / ffmpeg | `C:\\comfyui\\venv`（Python 3.13）· ffmpeg 9.0.2（imageio-ffmpeg 内置） |")
    A("| 外部网络依赖 | 无（本次全部本地模型；许可原文快照经 hf-mirror 获取后落盘） |")
    A("")
    A("| 模型 slug | 模型 | 许可（快照） | 角色 | 发布状态 |")
    A("|---|---|---|---|---|")
    for m in reg["models"]:
        role_short = {"ace-step-1-5-xl-turbo": "人声+器乐 48 kHz", "minimax-music-3": "人声+器乐 原生 44.1 kHz", "ace-music-v1-flash": "人声+器乐 48 kHz", "stable-audio-3-medium-base": "仅器乐（Base 权重）"}.get(m["id"], m.get("role", ""))
        A(f"| {m['id']} | {m['name']} | {m['license']['name']}（{m['license']['short']}） | {role_short} | {m.get('release_status_default', 'open')} |")
    A("")
    A("## 4. 音频生产结果（S2–S4，36 条）")
    A("")
    A("评分格式：`QA / 五维总分(50)`；`pending_review` 仅表示发布状态，QA 与评分照常。")
    A("")
    A("| 主题 | 形态 | 规格（BPM/调/时长/循环） | ace-step-1-5-xl-turbo | minimax-music-3 | ace-music-v1-flash | stable-audio-3-medium-base Base | 自动首选 | MV 发布状态 |")
    A("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        m = {x["model_id"]: x for x in r["models"]}
        def cell(mid):
            x = m.get(mid)
            if not x or x.get("qa") is None:
                return "—"
            best = " ★" if mid == r["best_model"] else ""
            return f"{x['qa'].upper()} {r.get('best_total') if False else ''}".strip()
        # 用 theme detail 里的 dims/total
        detail = load_json(STUDIO / "site-data" / "themes" / f"{r['theme_id']}.json") or {}
        tr = {t["model_id"]: t for t in detail.get("tracks", [])}
        def cell2(mid):
            x = m.get(mid)
            if not x:
                return "—"
            t = tr.get(mid, {})
            best = " ★" if mid == r["best_model"] else ""
            return f"{str(x.get('qa')).upper()} / {t.get('total', '—')}{best}"
        spec = f"{r['bpm']} / {r['keyscale']} / {r['duration_requested_s']}s / {'循环' if r['loop'] else '一次性'}"
        A(f"| {r['theme_id']} {r['title']} | {'人声' if r['vocal'] else '器乐'} | {spec} | {cell2('ace-step-1-5-xl-turbo')} | {cell2('minimax-music-3')} | {cell2('ace-music-v1-flash')} | {cell2('stable-audio-3-medium-base')} | {r['best_model']} | {r['best_release_status']} |")
    A("")
    A("### 4.0 人声主题歌词完整度门禁（本地 ASR，100% 行被唱到）")
    A("")
    A("| 主题 | 公开首选（open） | 歌词覆盖 | 门禁 | 缺失行 | MV 片段内字幕句数 |")
    A("|---|---|---:|---|---|---:|")
    for r in rows:
        if not r["vocal"]:
            continue
        tdir = STUDIO / "themes" / r["category_slug"] / r["theme_id"]
        bp = load_json(tdir / "review" / "best-pick.json") or {}
        pub = bp.get("public_best_pick") or bp.get("best_pick") or {}
        lyr = pub.get("lyric") or {}
        sb = load_json(tdir / "mv" / "storyboard.json") or {}
        A(f"| {r['theme_id']} {r['title']} | {pub.get('model_slug') or '—'} | {lyr.get('lines_matched')}/{lyr.get('lines_total')} ({float(lyr.get('coverage') or 0):.0%}) | {'PASS' if lyr.get('gate_pass') else 'FAIL'} | {lyr.get('missing_lines', [])} | {len(sb.get('lyric_cues', []))} |")
    A("")
    A("门禁方法：本地 `faster-whisper-small` 30s 分窗转写 + 无声调拼音字符级模糊匹配 + 单调区间 DP 对齐 `lyrics/lyrics.txt`；全部歌词行被唱到（coverage=100%）才过门禁。未过门禁的曲目不能成为 best-pick，公开首选还必须 `release_status=open`。")
    A("")
    A("### 4.1 各主题对比结论（自动评审）")
    A("")
    for r in rows:
        detail = load_json(STUDIO / "site-data" / "themes" / f"{r['theme_id']}.json") or {}
        best = detail.get("review", {}).get("best") or {}
        dims = best.get("dimensions") or {}
        dim_txt = " / ".join(f"{cn} {dims.get(k, '—')}" for k, cn in DIM_CN)
        bmid = best.get("model_id") or best.get("best_model") or r.get("best_model")
        A(f"- **{r['theme_id']} {r['title']}** → 首选 **{bmid} {best.get('model_name','')}**（{best.get('total')}/50；{dim_txt}；发布状态 {best.get('release_status')}）")
    A("")
    A("逐曲打分、频段/立体声/动态等原始特征见各主题 `review/compare.md` 与 `compare.json`。")
    A("")
    A("## 5. S4 五维评审方法（自动代理指标）")
    A("")
    A("1. **硬门禁**：`qa_audio.py` 12 项客观检查（解码、48 kHz、立体声、-16 LUFS ±0.5、真峰值 ≤ -1 dBTP、零削波、非静音、起始静音 ≤ 5 s、MP3 48 kHz、时长 0.5–1.6× 目标）；未通过记 `rejected`，不进公开素材库、不参与排名。")
    A("2. **五维打分（各 10 分）**：`风格/场景贴合度`（QA、时长贴合、节拍估计、循环首尾包络相关）；`编曲层次`（频段平衡、立体声宽度、频谱平坦度、起音密度）；`人声/旋律质量`（人声频段占比与 2–6 Hz 调制；器乐用频谱平坦度/起音密度/频谱质心）；`动态与情绪推进`（1 s 窗 RMS 动态范围、后半段推进斜率、结尾回落、段落起伏）；`瑕疵控制`（削波/静音/直流/高频刺耳/QA 失败惩罚）。")
    A("3. **排序**：人声主题先过本地 ASR 歌词完整度门禁（100% 行被唱到）→ 总分 → 立体声宽度 → 主题模型顺序；器乐主题按总分 → 立体声宽度 → 主题模型顺序。公开首选只在 `release_status=open` 且通过门禁的合格曲目中排序；若无人通过宁可留空，不回退到未过门禁曲目。`compare.md`、`compare.json` 标注 `selection_basis=automated_proxy_review+local_lyric_check`（人声）。")
    A("4. **局限（如实说明）**：代理指标不能替代人耳对旋律、歌词咬字、音色质感与风格语义的判断；本批评分区分度有限（总分集中在 42.6–45.6/50），同分靠空间感代理与顺序决定，**首选结论仅作参考**；minimax-music-3 节拍估计对人声曲目偏低属估计器偏差，未用于扣分。歌词门禁基于本地 ASR 与拼音模糊匹配，能可靠拦截明显漏唱/截断，但仍不能完全替代人工复听咬字与情感。")
    A("")
    A("## 6. S5 最佳配 MV 结果（10 支）")
    A("")
    A("规格：1280×704 @24 fps，H.264 yuv420p + AAC 320 kbps 48 kHz；每镜 4.0 s（LTX gen_len 97 帧取 96 帧）；关键帧 Z-Image Turbo（8 步）→ LTX-2.5 22B distilled NVFP4 两阶段 i2v（640×352 9 步 → ×2 上采样 → 1280×704 4 步）→ ASS 字幕（Noto Serif/Sans SC）→ ffmpeg 合成。**成片音轨只用 best-pick 的 `master.wav` 前 N 秒并淡出，不采用视频模型自带音频。**")
    A("")
    A("| 主题 | 成片时长 | 镜数 | 音乐（best-pick） | MV QA | 成片 | 封面 | 分镜表 |")
    A("|---|---:|---:|---|---|---|---|---|")
    for r in rows:
        tid = r["theme_id"]
        slug = r["category_slug"]
        d = f"themes/{slug}/{tid}/mv"
        mvq = load_json(STUDIO / d / "qa.json") or {}
        det = mvq.get("details", {})
        mvs = load_json(STUDIO / d / "storyboard.json") or {}
        st = str(mvq.get("status", "missing")).upper()
        fail = f"（{', '.join(mvq.get('failed', []))}）" if mvq.get("failed") else ""
        A(f"| {tid} {r['title']} | {det.get('duration_s', '—')}s | {len(mvs.get('shots', []))} | {r['best_model']}（{r['best_release_status']}） | {st}{fail} | `{d}/final/{tid}_mv.mp4` | `{d}/final/cover.jpg` | `{d}/final/storyboard.jpg` |")
    A("")
    A("**MV 规格说明**：本批为“示范精剪版”——取最佳曲目精华段（1-01 / 4-01 / 17-01 / 6 个器乐主题 48 s；18-01 28 s，源曲 30 s）。**人声主题（1-01、4-01、17-01、18-01）字幕由实际使用音轨的本地 ASR 对齐生成**，只显示 MV 片段内真实唱到的歌词行（`storyboard.json → lyric_cues`；4-01 前 48 s 含 11.8 s 前奏与末 2.8 s 片尾卡，因此显示 6 句）；器乐主题仍为每镜分镜氛围字幕。**画面仍沿用原分镜关键帧/视频资产**：个别镜头与歌词句不是逐字直译（例如 4-01 第 3 句“父亲沉默的背影”对应镜头仍是弹吉他青年），若需逐镜严格对应需重生成 keyframes/shots。")
    A("")
    A("## 7. 许可与发布状态")
    A("")
    pend_assets = [x for x in cat["assets"] if x.get("release_status") == "pending_review"]
    pend_themes = sorted(set(x["theme_id"] for x in pend_assets))
    pend_mv = [m for m in cat["mvs"] if m.get("release_status") == "pending_review"]
    A(f"- **pending_review**：ace-music-v1-flash（ACE Music V1 Flash）全部 {len(pend_assets)} 条曲目，覆盖主题 {', '.join(pend_themes)}；其中 {', '.join(m['theme_id'] for m in pend_mv) or '无'} 的 MV 同为 pending_review。均照常产出、对比、教学与 QA，但**不进入 `exports/music/` 公开下载目录**。")
    A("- **ace-step-1-5-xl-turbo / minimax-music-3**：`open`（minimax-music-3 需在商用界面显著展示 “MiniMax-Music3”，年收入 > 2000 万美元需书面授权，服务化需安全保障）。")
    A("- **stable-audio-3-medium-base Base**：仅用于器乐主题，`open`（年收入 < 100 万美元免费商用，商用须在 stability.ai/community-license 注册，显著展示 “Powered by Stability AI” + NOTICE）。")
    A("- **视频/关键帧**：关键帧 Z-Image Turbo；视频 LTX-2.5 22B distilled NVFP4；字体 Noto Serif/Sans SC（OFL 1.1）；每支 MV 的 `mv/license-card.md` 分列音乐模型 + 视频模型 + 字体。")
    A("- **统一口径**：模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权；不写“绝对无版权风险”。")
    A("")
    A("## 8. 问题与修复记录")
    A("")
    A("- **minimax-music-3 / stable-audio-3-medium-base 原生 44.1 kHz**：模型原始输出采样率为 44100 Hz（ace-step-1-5-xl-turbo/ace-music-v1-flash 为 48000 Hz），母带阶段统一重采样到 48 kHz，`recipe.json` 记录 `native_sample_rate` 与母带指标；非 QA 失败。")
    A("- **20-01 minimax-music-3 母带迭代抖动（已修复并重跑）**：首轮 72 s 曲目 raw 真峰值 0.0 dBFS，旧母带循环在“限幅 → 关限幅 → 降增益”间振荡，成品 −18.4 LUFS 未过 `master_lufs_in_range`。已修正 `studio_common.master_audio`：限幅一旦启用不再关闭、容差 0.4 LU、保留最优迭代；重跑后 −16.3 LUFS / TP −1.4 dBTP，PASS。其余 35 首未受影响。")
    A("- **MV 合成**：`concat` 相对路径导致 18-01 首次合成失败，已改为绝对路径；片尾信息与末镜字幕重叠，已让最后 2.8 s 仅显示片尾信息。18-01 重合成后 QA PASS。")
    A("- **MV 音轨截段响度（已修复并重合成）**：MV 音轨只取 best-pick `master.wav` 的前 48 s（整首按 −16 LUFS 母带），对 EDM/国风这类前段偏安静的主题，截段后响度低于整首均值——11-01 首轮 −18.7 LUFS、13-01 −18.3 LUFS，未过 `audio_loudness_ok`（−16 ± 1.2 LU）。已在 `mv_worker.py` 合成阶段加“截段响度守卫”：先测带淡出的截段响度，若超出 QA 窗口则加静态增益回 −16 LUFS；若真峰值超 −1 dBTP 则叠加 alimiter 并迭代增益（13-01：+2.5 dB + limiter）。重合成后 11-01 −16.1 LUFS、13-01 −16.3 LUFS，QA PASS（均在 −16 ± 1.2 内，非逐字对齐的旁路增益不影响画面）。其余 8 支截段本身在窗口内，未改动。")
    A("- **ace-music-v1-flash 发布状态**：按红线默认 `pending_review`，未改动任何许可快照。")
    A("- **人声 MV 选曲漏唱 / 字幕为手写分镜硬排（已修复，fb-2026-12-30-005）**：用户预览 4-01 时发现演唱与字幕不同步、内容不一致。核查确认旧版最佳配 ACE-Step 120s 漏唱 4-01 第 1–2 行，且人声 MV 字幕来自 `mv_storyboards.py` 手写分镜、按每镜 4 s 硬排，与真实演唱时间轴无关；1-01/17-01/18-01 也被门禁发现不同程度漏唱。已新增 `core/lyric_check.py`（本地 faster-whisper-small 分段转写 + 拼音 DP 对齐，100% 行门禁），`review_theme.py` 人声主题先过门禁再排序、公开首选需 open + 门禁，`mv_worker.py` 新增 `sync-lyrics` 用实际音轨对齐结果生成字幕并拒绝未过门禁的 best-pick；按规格重生成 1-01（150s）/ 4-01（165s）/ 17-01（75s，seed 2026122905）/ 18-01（30s，seed 2026122905），4 支人声 MV 全部重做音轨与字幕并 QA PASS（公开首选分别 25/25、24/24、17/17、9/9）。")
    A("- **母带限幅振荡复现（4-01 ACE Music 165s，已修复，fb-2026-12-30-006）**：fb-001 的修复只避免限幅开关振荡，但旧循环仍在上一轮产物上叠加增益/限幅，且 0.6 dB 采样限幅余量不足，4-01 ACE Music 165s 在 -2.5/-3.4 dB 间振荡并落在 -19.4 LUFS。已改为每轮从重采样后的原始信号单次处理，并按真峰值过冲自适应加深限幅余量；重做后 -16.1 LUFS / -1.1 dBTP，QA PASS。")
    A("- **自动评审无人工试听**：见 §5 局限说明。")
    A("")
    A("## 9. 耗时统计（墙钟，自动记录）")
    A("")
    A("| 阶段 | 耗时 | 备注 |")
    A("|---|---|---|")
    A("| Step 0–1（taxonomy、模型登记、许可快照、SHA-256） | 约 25 分钟 | 含 hf-mirror 许可原文下载与 14 个权重文件哈希 |")
    A("| Step 2（四模型冒烟） | 约 10 分钟 | ace-step-1-5-xl-turbo 12.1 s / minimax-music-3 21.1 s / ace-music-v1-flash 12.2 s / stable-audio-3-medium-base Base 9.0 s，全 PASS |")
    A("| S0–S1（10 主题主题卡/歌词/提示词） | 约 15 分钟 | — |")
    A(f"| S2–S3 音频（36 首，模型推理墙钟合计） | {summ['sum_elapsed_s']} s ≈ {summ['sum_elapsed_s']/60:.1f} 分钟 | 含 20-01 minimax-music-3 重跑 69 s；分模型均值见下 |")
    for mid in ("ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"):
        if mid in summ["avg_elapsed_by_model"]:
            A(f"| └ {mid} 均值 | {summ['avg_elapsed_by_model'][mid]} s / 首 | 共 {len([x for r in rows for x in r['models'] if x.get('model_id') == mid])} 首 |")
    A(f"| S5 关键帧（Z-Image Turbo，{sum(len(load_json(STUDIO / 'themes' / r['category_slug'] / r['theme_id'] / 'mv' / 'storyboard.json').get('shots', [])) for r in rows)} 镜） | {sum(kf_sec.values())/60:.1f} 分钟 | 约 4.5–9 s/张 |")
    A(f"| S5 镜头（LTX-2.5 i2v，97 帧/镜） | {sum(shot_sec.values())/60:.1f} 分钟 | 约 57–66 s/镜（含模型换入与 /free） |")
    A("| S5 合成/QA + S6 打包 | 约 15 分钟 | ffmpeg 合成每支 15–30 s |")
    A("")
    A("## 10. 待确认事项 / 下一步")
    A("")
    A("1. **是否进入第 2 批**（按 `batches/plan.json` 的 10 个主题：每批 10 主题 ≈ 35–40 曲 + 10 支 MV，预计同量级 3 小时）。")
    A("2. **MV 形态**：当前为 28–48 s 示范精剪版；人声主题字幕已接入本地 ASR 逐句对齐（仅显示片段内实际唱到的行），画面仍为原分镜资产；是否需要重生成与歌词逐镜严格对应的画面、或扩成长版 MV，待确认。")
    A("3. **人工复听**：自动评审与歌词门禁已给出每主题首选，建议至少对 10 个首选各听 20–30 s 确认；如需换选，可直接改 `best-pick.json` 并重跑该主题 MV（先 `mv_worker.py setup --theme <tid> --force` 重建 storyboard/字幕，再重合成；或按 `mv_runner.ps1` 流程）。")
    A("4. **ace-music-v1-flash pending_review**：ACE Music V1 Flash 的公开下载仍挂起，待核对“服务化需授权”条款或取得授权后再放开；不影响其参与对比与教学。")
    A("")
    A("---")
    A(f"_报告由 `core/write_report.py` 自动生成；数据截至 {now_iso()}。_")

    out = bdir / "验收报告.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[report] wrote {out}", flush=True)


if __name__ == "__main__":
    main()