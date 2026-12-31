# -*- coding: utf-8 -*-
"""build_preview.py — 由 site-data 生成第 1 批可视化预览页 site-data/preview.html（本地打开即可试听/看 MV）。"""
from __future__ import annotations

import html
import json

from studio_common import STUDIO, load_json


def rel_from_site(p):
    """site-data/ 下的页面引用 music-studio 根目录文件：../<path>"""
    return "../" + p


def main():
    idx = load_json(STUDIO / "site-data" / "themes_index.json") or {}
    home = load_json(STUDIO / "site-data" / "home.json") or {}
    themes = []
    for t in idx.get("themes", []):
        if not t.get("published"):
            continue
        d = load_json(STUDIO / "site-data" / "themes" / f"{t['id']}.json")
        if d and d.get("published"):
            themes.append(d)
    data = {"home": home, "themes": themes}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI 音乐工坊 · __BATCH__ 预览</title>
<style>
:root { --bg:#0f1218; --card:#171b24; --line:#262c39; --tx:#e9edf5; --mut:#93a0b5; --acc:#f3b25f; --ok:#4cc38a; --warn:#f0b429; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--tx); font: 15px/1.6 "Noto Sans SC","Microsoft YaHei",system-ui,sans-serif; }
header { padding: 28px 32px 18px; border-bottom:1px solid var(--line); background:linear-gradient(135deg,#141927,#1c1524); }
header h1 { margin:0 0 6px; font-size:26px; letter-spacing:.5px; }
header p { margin:0; color:var(--mut); }
.stats { display:flex; gap:14px; flex-wrap:wrap; margin-top:16px; }
.stat { background:#0e121a; border:1px solid var(--line); border-radius:10px; padding:8px 14px; font-size:13px; color:var(--mut); }
.stat b { color:var(--tx); font-size:18px; margin-right:4px; }
.wrap { display:grid; grid-template-columns: 240px 1fr; gap:0; max-width:1500px; margin:0 auto; }
nav { position:sticky; top:0; align-self:start; height:100vh; overflow:auto; padding:18px 14px; border-right:1px solid var(--line); }
nav a { display:block; padding:8px 10px; border-radius:8px; color:var(--mut); text-decoration:none; font-size:13px; }
nav a:hover { background:var(--card); color:var(--tx); }
main { padding: 22px 28px 80px; }
.theme { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px 22px; margin-bottom:28px; }
.theme h2 { margin:0 0 4px; font-size:20px; }
.meta { color:var(--mut); font-size:13px; margin-bottom:14px; }
.badge { display:inline-block; padding:1px 8px; border-radius:999px; font-size:12px; border:1px solid var(--line); margin-right:6px; }
.badge.open { color:var(--ok); border-color:#2c5a44; }
.badge.pending_review { color:var(--warn); border-color:#5c4a1d; }
.grid2 { display:grid; grid-template-columns: 1.05fr 1fr; gap:18px; align-items:start; }
@media (max-width: 1000px) { .wrap { grid-template-columns:1fr; } nav { position:static; height:auto; border-right:none; border-bottom:1px solid var(--line); display:flex; flex-wrap:wrap; gap:4px; } .grid2 { grid-template-columns:1fr; } }
.cover { width:100%; border-radius:10px; border:1px solid var(--line); display:block; }
.noimg { aspect-ratio: 16/9; border-radius:10px; border:1px dashed var(--line); display:flex; align-items:center; justify-content:center; color:var(--mut); font-size:13px; }
video { width:100%; border-radius:10px; border:1px solid var(--line); background:#000; margin-top:6px; }
table { width:100%; border-collapse:collapse; font-size:13px; margin-top:8px; }
th, td { padding:6px 8px; border-bottom:1px solid var(--line); text-align:left; }
th { color:var(--mut); font-weight:500; }
td.num { text-align:right; font-variant-numeric: tabular-nums; }
.track { border:1px solid var(--line); border-radius:10px; padding:10px 12px; margin-bottom:8px; background:#121722; }
.track .top { display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; font-size:13px; margin-bottom:6px; }
.track b { font-size:14px; }
audio { width:100%; height:34px; }
.links { margin-top:10px; font-size:13px; display:flex; gap:14px; flex-wrap:wrap; }
.links a { color:var(--acc); text-decoration:none; }
.note { color:var(--mut); font-size:12.5px; margin-top:10px; }
h3 { font-size:14px; color:var(--mut); font-weight:500; margin:14px 0 6px; }
</style>
</head>
<body>
<header>
  <h1>AI 音乐工坊 · __BATCH__ 预览（本地 4 模型池 · 混合试点）</h1>
  <p>本地 4 模型池 · 同题多模型对比 · 每主题 1 支示范 MV · 全部本地模型生成 · 模型许可允许免费商用（附条件）</p>
  <div class="stats" id="stats"></div>
</header>
<div class="wrap">
  <nav id="nav"></nav>
  <main id="main"></main>
</div>
<script id="data" type="application/json">__PAYLOAD__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const c = D.home.counts || {};
document.getElementById('stats').innerHTML = [
  ['主题', c.themes_published + ' / ' + c.themes_total],
  ['模型级曲目', c.tracks_total + '（QA 通过 ' + c.tracks_passed + '）'],
  ['pending_review', c.tracks_pending_review + ' 条'],
  ['最佳配 MV', (c.mvs_passed||0) + ' / 10'],
  ['类别总数', c.categories],
].map(x => `<div class="stat"><b>${esc(x[1])}</b>${esc(x[0])}</div>`).join('');

const nav = document.getElementById('nav');
nav.innerHTML = D.themes.map(t => `<a href="#t-${esc(t.theme_id)}">${esc(t.theme_id)} · ${esc(t.title)}</a>`).join('');

const dimNames = {fit:'贴合', arrangement:'编曲', vocal_or_melody:'人声/旋律', dynamics:'动态情绪', flaw_control:'瑕疵'};
function badge(st){ return `<span class="badge ${esc(st)}">${esc(st)}</span>`; }
function localPreview(rel){ if(!rel) return null; const i = rel.indexOf('previews/'); return i >= 0 ? '../' + rel.slice(i) : '../' + rel; }

document.getElementById('main').innerHTML = D.themes.map(t => {
  const mv = t.mv;
  const cover = mv ? `<img class="cover" src="${esc('../' + mv.files.cover)}" alt="cover">` : `<div class="noimg">封面生成中…</div>`;
  const video = (mv && mv.status === 'pass') ? `<video controls preload="metadata" poster="${esc('../' + mv.files.cover)}"><source src="${esc('../' + mv.files.mp4)}" type="video/mp4"></video>` : `<div class="note">MV 尚未生成 / 未通过 QA</div>`;
  const tracks = t.tracks.map(tr => {
    const dims = tr.dimensions ? Object.keys(dimNames).map(k => `${dimNames[k]} ${tr.dimensions[k]}`).join(' · ') : '—';
    const pv = localPreview(tr.preview);
    const audio = pv ? `<audio controls preload="none" src="${esc(pv)}"></audio>` : (tr.export_mp3 ? `<audio controls preload="none" src="${esc('../' + tr.export_mp3)}"></audio>` : `<div class="note">${esc(tr.release_status)}：公开下载挂起，可在主题目录 models/${esc(tr.model_slug)}/ 内试听。</div>`);
    const lyr = tr.lyric ? ` · 歌词 ${esc(tr.lyric.lines_matched)}/${esc(tr.lyric.lines_total)} 行 ${tr.lyric.gate_pass ? '✓ 完整' : '✗ 缺行 ' + esc((tr.lyric.missing_lines||[]).join(','))}` : '';
    return `<div class="track">
      <div class="top"><div><b>${esc(tr.model_name)} · ${esc(tr.model_slug)}</b> ${tr.is_best_pick ? '★ 自动首选（参考）' : ''} ${badge(tr.release_status)}</div>
      <div>${esc(tr.qa_status.toUpperCase())} · 总分 ${esc(tr.total ?? '—')}/50 · ${esc(Number(tr.duration_actual).toFixed(1))}s${lyr} · ${esc(tr.bpm || t.bpm)} BPM · ${esc(tr.keyscale || t.keyscale)}</div></div>
      ${audio}
      <div class="note">${esc(dims)}　|　许可：${esc(tr.license.name)}（${esc(tr.license.short)}）</div>
    </div>`;
  }).join('');
  const files = mv ? `<div class="links">
      <a href="${esc('../' + mv.files.storyboard_md)}" target="_blank">分镜表</a>
      <a href="${esc('../' + mv.files.license_card)}" target="_blank">MV 许可卡</a>
      <a href="${esc('../' + t.links.compare_md)}" target="_blank">对比卡</a>
      <a href="${esc('../' + t.links.tutorial)}" target="_blank">复现教程</a>
      <a href="${esc('../' + t.links.license_card)}" target="_blank">音频许可卡</a>
    </div>` : `<div class="links"><a href="${esc('../' + t.links.compare_md)}" target="_blank">对比卡</a><a href="${esc('../' + t.links.tutorial)}" target="_blank">复现教程</a></div>`;
  const tags = ['purpose','style','mood','mv_scene'].map(k => (t.tags[k]||[]).join(' / ')).filter(Boolean).join('　·　');
  return `<section class="theme" id="t-${esc(t.theme_id)}">
    <h2>${esc(t.theme_id)} · ${esc(t.title)} ${t.vocal ? '人声' : '器乐'} ${t.tracks.find(x=>x.is_best_pick) ? badge(t.tracks.find(x=>x.is_best_pick).release_status) : ''}</h2>
    <div class="meta">${esc(t.category_name)}　|　${esc(t.bpm)} BPM · ${esc(t.keyscale)} · ${esc(t.duration_requested_s)}s · ${t.loop ? '循环' : '一次性'}　|　${esc(tags)}</div>
    <div class="grid2">
      <div>${cover}<div class="note">${esc(t.mv_direction.concept)}</div></div>
      <div><h3>最佳配 MV（${esc(mv ? mv.duration_s + 's / ' + mv.shot_count + ' 镜' : '—')}${mv && mv.audio_model ? ' · 音乐 ' + esc(mv.audio_model_name || mv.audio_model) : ''}）</h3>${video}</div>
    </div>
    <h3>同题多模型对比（自动首选参考：${esc(t.best_pick_slug || '—')} · 公开首选：${esc(t.public_best_pick_slug || '—')}）</h3>
    ${tracks}
    ${files}
  </section>`;
}).join('');
</script>
</body>
</html>"""
    page = page.replace("__PAYLOAD__", payload).replace("__BATCH__", str(home.get("batch") or "batch"))
    out = STUDIO / "site-data" / "preview.html"
    out.write_text(page, encoding="utf-8")
    print(f"[preview] {out} ({out.stat().st_size/1024:.0f} KB)", flush=True)


if __name__ == "__main__":
    main()