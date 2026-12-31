# AI 音乐工坊与教学管线（music-studio）

> 本地 4 模型池 · 220 主题（101 人声 + 119 器乐，期望 779 曲 + 220 支示范 MV）· 同题多模型对比 · 管线与素材库同步 · 运行经验反哺双站。
> 唯一权威规划：`../AI音乐工坊与教学管线总规划-v3.md`；网站落地：`../AI音乐工坊-融入midicn网站方案-v1.md`、`../AI音乐双站一体化总方案-v1.md`。
> 与个人 MV 线（`songs/01-shanfeng-mv/`、YuE 歌）完全隔离；本目录所有新产出只写进 `music-studio/`。

## 1. 模型池与许可（固定 4 个，全部本地）

| 模型 slug | 模型 | 权重 | 角色 / 原生采样率 | 许可（快照见 `models/licenses/`） | 默认发布状态 |
|---|---|---|---|---|---|
| `ace-step-1-5-xl-turbo` | ACE-Step 1.5 XL Turbo | `diffusion_models/acestep_v1.5_xl_turbo_bf16.safetensors` + DualCLIP qwen_0.6b/4b_ace15 + `vae/ace_1.5_vae.safetensors` | 人声 + 器乐；48000 Hz；8 步 | MIT License | open |
| `minimax-music-3` | MiniMax Music 3 | `diffusion_models/minimax_music3_dit_int8_convrot.safetensors` + TE + DAV | 人声 + 器乐；实测原生 44100 Hz；30 步 | MiniMax Music 3 Community License | open |
| `ace-music-v1-flash` | ACE Music V1 Flash INT8 | `checkpoints/ace_music_v1_flash_int8_convrot.safetensors` | 人声 + 器乐；48000 Hz；15 步（sampler ab3） | ACE Music v1 Flash Community License（TimeDomain） | **pending_review** |
| `stable-audio-3-medium-base` | Stable Audio 3 Medium Base | `checkpoints/stable_audio_3_medium_base.safetensors`（**禁用蒸馏版** `stable_audio_3_medium.safetensors`） | 纯器乐 / 氛围 / 音效；实测原生 44100 Hz；50 步 | Stability AI Community License | open（仅器乐） |

- 人声主题跑 `ace-step-1-5-xl-turbo` / `minimax-music-3` / `ace-music-v1-flash`；器乐主题再加 `stable-audio-3-medium-base`，后者不参与人声主对比。
- 历史旧代号映射只保留在 `models/model-id-map.json`（迁移与追溯用），业务数据、目录、字段与页面一律使用 slug 或模型全名。
- **对外统一口径**：模型许可允许免费商用（附条件）+ 建议标注 AI 生成 + 不保证独占版权；不要写“绝对无版权风险”。
- 许可条件摘要：`ace-step-1-5-xl-turbo` 保留 MIT 声明；`minimax-music-3` 商用界面显著展示 “MiniMax-Music3”，年营收 ≥ 2000 万美元需另行授权、服务化需安全保障；`ace-music-v1-flash` 年营收 > 50 万美元 30 天内书面通知并需授权、服务化需单独书面授权、须展示 “ACE Music”（https://acemusic.ai）与 NOTICE、输出默认 `pending_review`；`stable-audio-3-medium-base` 年营收 < 100 万美元免费商用、商用须在 stability.ai/community-license 注册、显著展示 “Powered by Stability AI” + NOTICE。
- 权重 SHA-256、字节数、节点模板与默认参数：`models/model-registry.json`；许可矩阵：`models/license-matrix.md`。

## 2. 目录结构

```text
music-studio/
├─ README.md / PUBLISHING.md / .gitignore
├─ catalog.json                            # 全站唯一数据源（schema v2）
├─ models/{model-registry.json, model-id-map.json, license-matrix.md, licenses/, t0-migration-report.json}
├─ taxonomy/{categories.json, themes.json, tag-vocabulary.json}
├─ core/
│  ├─ build_taxonomy.py / build_registry.py / studio_common.py / workflows.py / qa_audio.py
│  ├─ migrate_t0.py                        # T0：旧代号/旧分类目录 → slug，补齐 v3 字段
│  ├─ smoke_test.py / seed_batch01.py / batch_summary.py / write_report.py
│  ├─ run_theme.py / review_theme.py / lyric_check.py / mv_storyboards.py / mv_worker.py / mv_runner.ps1
│  ├─ make_previews.py                     # 36 条 25s 预览 + 10 支 15s MV teaser
│  ├─ build_catalog.py                     # 素材卡/许可卡/教程/导出/catalog/site-data v2
│  ├─ build_downloads.py                   # 本地 Release 资产包 + downloads.json
│  ├─ build_site_projection.py             # 投影到 content/ai-music-studio（data + previews）
│  ├─ build_preview.py                     # 本地预览页 site-data/preview.html
│  ├─ check_catalog.py                     # 回归门禁（220/779 计数、slug、许可、导出、预览、下载）
│  └─ queue_state.json                     # 22 批队列状态
├─ themes/<category-slug>/<theme-id>/      # category-slug 已迁移为 ASCII（如 01-mandarin-pop）
│  ├─ theme.json  prompts/{master.md,<model-slug>.txt}  lyrics/lyrics.txt
│  ├─ models/<model-slug>/{raw.flac, master.wav, music_320k.mp3, recipe.json, workflow.json}
│  ├─ review/{compare.json, compare.md, best-pick.json}
│  ├─ asset/{<model-slug>.md, license-card.md}
│  ├─ tutorial/{README.md, workflow_<model-slug>.json}
│  └─ mv/{storyboard.json, storyboard.md, keyframes/, shots/, final/, license-card.md, qa.json, subs.ass, records/}
├─ batches/batch-01/{plan.json, summary.json, 验收报告.md} + batches/plan.json
├─ feedback/{ledger.jsonl, candidates/, applied/, README.md}
├─ previews/<tid>/{<model-slug>.mp3, mv_teaser_15s.mp4}
├─ exports/music/<tid>/<model-slug>/music_320k.mp3   # 仅 release_status=open 且 QA pass
├─ releases/studio-batch-01/*.zip + *.sha256          # 已上传 GitHub Release studio-batch-01 并通过 SHA-256 校验
├─ smoke/                                             # 四模型冒烟产物
└─ site-data/{home,library,tutorials,mvs,themes_index,licenses,downloads}.json
   site-data/themes/<tid>.json ×220 + preview.html + projection_report.json
```

内容仓投影目标（本地已生成并随站点构建发布）：`C:\Users\lingyan\Desktop\midicn\content\ai-music-studio\{data,assets\studio\previews}`；`data/` 同时包含 `crosslinks.json`（AI 学院 ↔ Studio 链接契约）与 `pipelines.json` / `demo-projects.json` / `project-schema.json`。

## 3. 单主题标准管线（S0–S7）

| 步骤 | 说明 | 命令 / 产物 |
|---|---|---|
| S0 主题卡 | 七维标签、歌词/曲式、BPM、调性、时长、循环性、画面方向 | `core/seed_batch01.py` → `theme.json`、`lyrics/lyrics.txt`、`prompts/master.md` |
| S1 提示词编译 | 由 master brief 编译 4 个模型入口提示词，语义一致 | `prompts/<model-slug>.txt` |
| S2 多模型生成 | 同题同提示词、统一 seed/时长/调性，逐个模型生成 | `core/run_theme.py --theme 1-01 --models ace-step-1-5-xl-turbo,minimax-music-3,ace-music-v1-flash` |
| S3 母带 | 48 kHz 立体声、-16 LUFS ±0.4、真峰值 ≤ -1 dBTP | `master.wav`、`music_320k.mp3` |
| S4 QA + 对比 | 客观 QA 硬门禁 + 五维评审（贴合/编曲/人声或旋律/动态情绪/瑕疵）；人声主题先过本地 ASR 歌词完整度门禁（100% 行被唱到） | `core/review_theme.py --theme 1-01` → `review/compare.json/.md`、`best-pick.json`（含 `best_pick` 与 `public_best_pick`）；歌词逐行结果 `review/lyric-check.json` |
| S5 最佳配 MV | 仅 best-pick 进画面：分镜→Z-Image Turbo 关键帧→LTX-2.5 i2v→ASS 字幕→合成→QA；人声字幕由 `sync-lyrics` 按实际音轨对齐生成 | `core/mv_runner.ps1` → `mv/final/<tid>_mv.mp4` + 封面 + 分镜表 + 许可卡 + `qa.json` |
| S6 素材/教学打包 | 素材卡、许可卡、教程、导出、catalog、site-data v2、预览、Release 打包、投影 | `make_previews.py` → `build_catalog.py` → `build_downloads.py` → `build_preview.py` → `build_site_projection.py` → `check_catalog.py` |
| S7 批次验收 | 汇总主题/曲目/对比/许可/耗时，停下等用户确认 | `core/batch_summary.py --batch batch-01`、`core/write_report.py --batch batch-01` → `batches/batch-01/验收报告.md` |

### 重新运行

```powershell
$py = 'C:\comfyui\venv\Scripts\python.exe'
$ms = 'C:\Users\lingyan\Desktop\midicn\content\local-ai-lyrics-song-music-mv-pipeline\music-studio'
# S2–S3 单主题
& $py "$ms\core\run_theme.py" --theme 1-01 --models ace-step-1-5-xl-turbo,minimax-music-3,ace-music-v1-flash --force
# S4 评审
& $py "$ms\core\review_theme.py" --theme 1-01 --force
# S5 MV
& "$ms\core\mv_runner.ps1" -Themes '1-01'
# S6 预览 / 打包 / 预览页 / 投影 / 门禁
& $py "$ms\core\make_previews.py" --all --mv-teasers
& $py "$ms\core\build_catalog.py" --batch batch-01
& $py "$ms\core\build_downloads.py" --batch batch-01
& $py "$ms\core\build_preview.py"
& $py "$ms\core\build_site_projection.py"
& $py "$ms\core\check_catalog.py" --batch batch-01
# S7 批次汇总 + 验收报告
& $py "$ms\core\batch_summary.py" --batch batch-01
& $py "$ms\core\write_report.py" --batch batch-01
```

**前置**：ComfyUI v0.50.0 在线（`http://127.0.0.1:8188`）；模型已在 `C:\comfyui-models` 对应子目录；ffmpeg 路径内置于 `core/studio_common.py`；人声歌词检查使用本地 `C:\comfyui-models\faster-whisper\small`（`faster-whisper==1.2.1`，可用环境变量 `STUDIO_ASR_MODEL` 覆盖，纯本地推理、无在线 API）。

## 4. 客观 QA 与五维评审

- **客观 QA（`core/qa_audio.py`，全部为硬门禁）**：raw/母带/MP3 完整解码；母带 48 kHz 立体声；-16 LUFS ±0.5；真峰值 ≤ -1 dBTP；零削波；非静音；起始静音 ≤ 5 s；MP3 48 kHz；时长 0.5–1.6× 目标。任一失败 → `rejected`，不进公开素材库。
- **五维评审（`core/review_theme.py`）**：风格/场景贴合度、编曲层次、人声或旋律质量、动态与情绪推进、瑕疵控制，各 10 分，总分 50。
  本批次没有人工试听，评分采用**可复现的声学代理指标**：时长/节拍估计/循环首尾包络相关、频段平衡/立体声宽度/频谱平坦度/起音密度、人声频段占比与调制、1 s 窗 RMS 动态范围与推进斜率、削波/静音/直流/高频刺耳惩罚。**结论为“自动评审首选”，定稿前建议人工复听。**
- `best-pick.json` 同时记录 `best_pick`（自动首选参考）与 `public_best_pick`（只在 `release_status=open`、QA 通过且过歌词门禁的曲目中排序）；人声主题排序先看歌词完整度门禁再按总分 → 立体声宽度 → 主题模型顺序，若无人通过门禁则 `best_model=None`（不回退到漏唱曲目）。
- **人声歌词完整度门禁（`core/lyric_check.py`，全部为硬门禁）**：`faster-whisper-small` 30 s 分窗（5 s 重叠）本地转写，无声调拼音字符级模糊匹配 + 单调区间 DP 对齐 `lyrics/lyrics.txt` 每行；全部歌词行被唱到（100%）才 `gate_pass`，结果写入 `review/lyric-check.json`（每行起止时间、缺失行、ASR 文本）。人声 MV 的 ASS 字幕由 `mv_worker.py sync-lyrics` 直接取该时间轴，只显示片段内实际唱到的行；未过门禁的 best-pick 不能建 MV。

## 5. MV 规格（示范精剪版）

- 每主题 1 支：1280×704 @24 fps，H.264 yuv420p + AAC 320 kbps 48 kHz；多数主题 **12 镜 × 4 s = 48 s**；18-01 为 7 镜 × 4 s = 28 s（源曲 30 s）。
- 音乐取 best-pick 的 `master.wav` 第 0 秒起精华段，结尾 1.8 s 淡出，不采用视频模型自带音频；合成带**截段响度守卫**（静态增益回 -16 LUFS，真峰值超限叠加 alimiter 迭代）。
- 关键帧 Z-Image Turbo；视频 LTX-2.5 22B distilled NVFP4 两阶段 i2v；ASS 字幕用 Noto Serif/Sans SC；末 2.8 s 只显示片尾信息，避免字幕重叠。
- **人声主题字幕**：由 `sync-lyrics` 按实际使用音轨的本地 ASR 逐句时间轴生成（`storyboard.json → lyric_cues`），只显示 MV 片段内真实唱到的行，不再用手写分镜字幕按每镜 4 秒硬排；器乐主题保持每镜氛围字幕。
- **画面边界**：本轮修复的是选曲、演唱音轨与字幕同步；画面仍沿用原 12/12/12/7 镜 keyframes/shots，个别镜头与歌词句不是逐字直译（如 4-01 第 3 句对应镜头仍是弹吉他青年），若要逐镜严格对应需重生成 keyframes/shots。
- 每支 MV 交付：`mv/final/<tid>_mv.mp4`、`cover.jpg`、`storyboard.jpg`、`storyboard.md`、`license-card.md`、`qa.json`、`subs.ass`。
- 发布状态跟随音乐 best-pick：若配乐为 `ace-music-v1-flash`（pending_review），MV 同样标 `pending_review`，不进入公开 MV 下载包。

## 6. 第 1 批（batch-01 · 混合试点 10 主题）与 T0 产物

- 10 主题：`1-01、4-01、17-01、18-01`（人声 ×3 = 12 首）+ `6-04、11-01、12-01、13-01、19-01、20-01`（器乐 ×4 = 24 首）= **36 条模型级曲目 + 10 支示范 MV**。
- 公开口径：36 条全 PASS；`release_status=open` **25 首**、`pending_review` **11 首**（10 首 `ace-music-v1-flash` 许可挂起 + 1 首 4-01 `ace-step-1-5-xl-turbo` 内容/法律挂起：全曲 ASR 发现 0–2 s 含非预期真人署名“词曲 李宗盛”且漏唱第 1–2 行，已撤下试听/导出）；10 支 MV 中 9 支随 open 曲目开放（1-01、4-01、17-01、18-01、6-04、11-01、12-01、13-01、20-01），1 支（19-01，配乐为 pending 的 ace-music-v1-flash）挂起。
- 本地已生成：`site-data/preview.html`（浏览器打开可试听/看 MV/看对比，人声主题显示歌词覆盖/门禁）；45 条 25 s 预览；10 支 15 s MV teaser；Release 资产包 3 个（open MP3 约 102.7 MB / 25 首、MV 174.8 MB / 9 支、records 约 1.0 MB / 626 条含逐文件 SHA-256 与 Stable Audio NOTICE），SHA-256 见 `site-data/downloads.json`；`content/ai-music-studio` 数据投影（231 个 JSON，含 `crosslinks.json`）。
- 台账与许可（2026-12-31 审计）：`batches/batch-01/provenance-ledger.json` + `生成台账审计报告.md` 串联 10 主题 / 36 曲 / 36 组 recipe+workflow / 10 MV（115 镜、230 个工作流）；`models/visual-tools-registry.json` 登记 Z-Image Turbo（Apache-2.0）、LTX-2.5（LTX-2.x Community License，1000 万美元门槛）、faster-whisper-small（MIT）、FFmpeg 9.0.2（本地 GPLv3 工具）、Noto Serif/Sans SC（OFL 1.1）、mp4-muxer（MIT）；10 支 MV 的 `license-card.md` 已重写。公开口径为“免费商用（附条件，非全部 OSI 开源）+ 建议标注 AI 生成 + 不保证独占版权 + 不承诺零法律风险”。
- 已知修复 8 条已回填 `feedback/ledger.jsonl` 与 `applied/`（新增 007 4-01 挂起、008 台账哈希链/视觉许可）。详见 `batches/batch-01/验收报告.md` 与 `生成台账审计报告.md`。

## 7. 红线与边界

1. 个人 MV 线独立：不改动 `songs/01-shanfeng-mv/`、`_local_handoff/原始素材备份_MV_山风跑过的地方_20261217/`、`构建工具_shanfeng_build/`；不重建 `songs/02-second-heartbeat/`、`scene-kits`。
2. 全部本地模型，不调用在线音乐/图像/视频模型或云 API。
3. 只用 4 模型池；`stable-audio-3-medium-base` 只用 Base 权重，严禁蒸馏版。
4. YuE2 全套与 SheetSage2 禁用，不进主轴。
5. `ace-music-v1-flash` 输出公开下载默认挂起 `pending_review`。
6. 不改 git 历史、不擅自 commit/push、不上传 Release、不改 DNS。
7. 新产出只写进 `music-studio/`；每批结束停下交验收报告，用户确认后再滚下一批。
8. 文本进 git、媒体进 GitHub Releases、内容仓只放 JSON + 25 s 预览，细则见 `PUBLISHING.md`。