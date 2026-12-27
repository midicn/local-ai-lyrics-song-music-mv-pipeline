# 10 · 生成记录、证据链与溯源

> 这个仓库的每个数字都应当能回答一个问题：**“凭什么？”** 这页是整条证据链的索引——数据在哪、原始日志长什么样、脱敏做了什么、怎么自己逐条核对、以及与原始制作说明的对应关系。

---

## 1. 证据链的四层结构

```
第 1 层 · 整理数据（给人看/给脚本用）     data/shotlist.json · song01.json · model_manifest.json · selection_candidates.json
              ▲ 由第 2、3、4 层汇总/摘录，不改数值
第 2 层 · 原始生成记录（机器写的）          records/mv/kf_log.jsonl · shots_log.jsonl · final_verify.json · base_timeline.json …
                                           records/music/song_records.json · asr_summary.json · mastering.json · abc/*
              ▲ 生成时逐条追加，时间是 2026-12-17
第 3 层 · 原始制作说明（人写的汇编）        records/original_notes/制作说明_山风跑过的地方_MV.md · 说明_山野民谣五首.md · 制作说明_云阶雪未归_MV.md
第 4 层 · 选型评测原文（2026-12-16 实测）    records/selection/image_model_bench_11models.md · video_model_bench_4models.md · music_*.md · ltx25_4k_test.md
              ▲ 相互独立，可交叉验证
第 5 层 · 原始产物哈希锚点                  data/original_outputs.sha256（53 条） + records/verification/selftest_20261227.json
```

**原则**：文档里出现任何数字，都可以在第 2 层日志中找到原始出处；第 1 层的 JSON 只做结构化摘录；遇到文档与记录不一致时，**以第 2 层原始记录为准**。

---

## 2. 记录文件索引（`records/`）

### 2.1 `records/mv/` — MV 视频侧

| 文件 | 是什么 | 关键数字 / 用途 |
|---|---|---|
| `kf_log.jsonl` | 04 关键帧逐镜日志（24 行） | 每行：`shot`、`seed`（202618200–202618223）、`status`、`seconds`（32.1–36.4）、`width/height`（1920×1088）、`steps=25`、`model`、`file`、`source`、完整 `prompt` 与 `negative_prompt` |
| `kf_render.log` | 04 终端输出节选 | `== START/OK sXX seed=… 3x.x s` 24 镜 |
| `kf.log` | 04 简版状态行（90 B） | `SKIP s01` 等续跑记录 |
| `shots_log.jsonl` | 05 LTX 逐镜日志（24 行） | 每行：`shot`、`seed`（Stage A 基 seed）、`length`（`gen_len`）、`target_frames`、`seconds`（54.4–331.3）、`width/height`（1920×1088）、`file`、`source`、完整 `prompt`（STYLE+motion+Audio） |
| `shots_render.log` | 05 终端输出节选 | 每镜 `START sXX len …`、进度 `[sXX 60s]`、`DONE sXX success …` 与 ComfyUI 返回的视频元数据（frame_count 与 `gen_len` 对应） |
| `base_timeline.json` | 06 输出记录 | `frames=2675`, `fps=24`, `size=[1920,1080]`, 每镜 `target_frames`, `elapsed_s=34.9` |
| `final_render.json` | 07 编码输出摘要 | `output=<MV_PROJECT>\\成片\\...mp4`, `frames=2675`, `fps=24`, `duration=111.4583`, `size_bytes=252892526`, `render_seconds=243.1`, `encoder_rc=0`, `decoder_rc=0`, `timestamp=2026-12-17 17:36:42` |
| `final_render.log` | 07 逐 120 帧进度日志 | `[1/2675] … 5.6 fps` → 稳态 `11.0–11.2 fps` → `[2675/2675]`、`ENCODE_DONE … elapsed=243.1s … size=252892526` |
| `final_ffmpeg.log` | 07 ffmpeg 标准输出/错误日志 | 原项目为空文件（无 warning） |
| `final_verify.json` | 08 生成的成片校验摘要（已脱敏） | 大小 252,892,526、时长 111.4583、2675 帧、1920×1080、H.264 High yuv420p、AAC-LC 48 kHz stereo 192 kbps、−16.0 LUFS、LRA 6.5 LU、−1.9 dBTP、SHA-256 `10d5ca20…46a8f8`、ffmpeg probe 前 12 行 |
| `asr_s01_seed20262001.json` | 最终用于字幕的 faster-whisper 逐词时间戳（19985 B） | 与 `records/music/asr_s01_seed20262001.json` 内容相同（MV 项目内的副本） |

### 2.2 `records/music/` — 歌曲侧

| 文件 | 是什么 | 关键数字 / 用途 |
|---|---|---|
| `song_records.json` | 15 个候选（s01、s03、s04、s05 各 3 个 + s02 追加的 20262014–16）的生成记录（对象，键为 `s0X_seedN`） | 每候选：`song_id`、`title`、`seed`、`status`、`generation_sec`、`requested_sec`、`model=YuE2-3B (INT8)`、`license=CC BY-NC 4.0`、`style` 全文、`lyrics` 全文、`flac`/`mp3`/`source_comfy`/`abc_file`（路径已脱敏）、`steps=32`、`sampler=dpm_2/sgm_uniform`、`mode=full`、`time`（2026-12-17 15:33:47–15:50:59）。s02 首批 3 个（20262011–13）的生成记录未归档，其 ASR 指标保留在 `asr_summary.json` |
| `asr_summary.json` | 18 个候选的 ASR 质检汇总（数组，18 项） | 每项：`base`（如 `s01_seed20262001`）、`song_id`、`seed`、`duration`、`file_sec`、`avg_ratio`、`coverage`（句覆盖比例，逐句阈值 0.6）、`line_ratios`、`first_word`、`last_word`、`lufs`、`tp` |
| `asr_s01_seed20262001.json` | 选定曲的逐词时间戳（全量 JSON：`segments[].words[]`） | 07 字幕引擎 `load_char_times()` 的唯一输入；18 句断言的数据源 |
| `asr.log` | 02 终端日志 | 18 候选逐一转写与汇总打印 |
| `drafts_asr_summary_short_10lines.json` | s01 最早 10 句短版 3 seed 的 ASR 汇总 | seed 20261901/02/03；时长 89.12 / 74.88 / 76.92 s；avg 0.683 / 0.789 / 0.500；`coverage` 0.7 / 0.9 / 0.4；用于说明为何弃短版改 18 句 |
| `mastering.json` | 五首母带记录（数组，5 项） | 每项：`idx`、`title`、`source_flac`/`flac`/`mp3`（路径已脱敏）、`gain_db`（s01 为 −1.47）、`before`/`after`（`input_i/input_tp/input_lra/input_thresh` 等）、`flac_mb`、`mp3_mb` |
| `master.log` | 03 日志 | 线性增益与复测 |
| `gen.log` | 歌曲生成阶段日志 | 五首批量生成时序 |
| `abc/s01_seed20262001.abc.txt` 等 7 份 | YuE2 生成的 ABC 曲谱（s01 三候选 + 其余四首选定） | 头部 `Q:1/4=…`、`K:…`、`M:…`；段落 `% intro/verse/chorus/interlude`；`Vocal`/`Ins` 双声部 |

### 2.3 `records/selection/` — 2026-12-16 选型评测原文（已脱敏）

| 文件 | 内容 | 被哪篇文档引用 |
|---|---|---|
| `image_model_bench_11models.md` | 11 个图像模型 × 3 主题 × 3 seed = 99 张；档位/耗时/逐条评语 | [02 §1](02-model-selection.md) |
| `video_model_bench_4models.md` | LTX-2.5 / MiniMax H3 / FastH3 / Wan2.2 同首帧同提示词约 5 s 实测 | [02 §2](02-model-selection.md)、[05](05-video-ltx25.md) |
| `ltx25_4k_test.md` | 4K 直出 502.1 s vs 分阶段 2 s 290.8 s vs 分阶段 3 s 506.3 s；峰值显存 23.6 GB | [02 §2.1](02-model-selection.md)、[05 §7](05-video-ltx25.md) |
| `music_instrumental_compare_4models.md` | MiniMax Music 3 / ACE Music V1 Flash / Stable Audio 3 Medium / ACE-Step 1.5 XL Turbo（同 30 s 提示词、同 seed 20261220）与许可 | [02 §3.1](02-model-selection.md) |
| `music_vocal_compare_3models.md` | MiniMax Music 3 / ACE Music V1 Flash / ACE-Step 1.5 XL Turbo 约 1 分钟带人声对比（seed 20261221/20261221/20261222） | [02 §3.2](02-model-selection.md) |

### 2.4 `records/original_notes/` — 原始制作说明

| 文件 | 说明 |
|---|---|
| `制作说明_山风跑过的地方_MV.md` | 2026-12-17 原 MV 项目的完整制作说明（成片规格/歌曲/模型清单/字幕引擎/逐镜耗时表/质检），本仓库 [01](01-overview.md)–[07](07-assembly-and-qc.md) 的主要一手依据 |
| `说明_山野民谣五首.md` | 五首民谣的作词、曲式、生成、ASR 筛选、母带与许可记录；[03](03-music-yue2.md) 的一手依据 |
| `制作说明_云阶雪未归_MV.md` | 前作 4K MV《云阶雪未归》（2026-12-17）的制作说明：Qwen-Image 2.1 与 LTX 两阶段工作流在上一支作品中的来源，也是 Qwen 许可核对记录的出处 |

### 2.5 `records/verification/` — 本次整理新增

| 文件 | 内容 |
|---|---|
| `selftest_20261227.json` | 2026-12-27 打包自检的结构化记录：py_compile、00 预检 READY、02 复跑、03 母带同 SHA、overlay 6 点 MAE、07→08→09 逐字节复现、01/04/05 未重跑的原因说明 |

> **许可复核（2026-12-27）**：逐项许可、输出授权链、原文链接与下一支内容的“完全免费商用”选型见 [`docs/13-license-inventory.md`](13-license-inventory.md) 与 [`data/license_inventory.json`](../data/license_inventory.json)。原始 `records/selection/` 与 `records/original_notes/` 保留 2026-12-16/17 当时口径（例如 Gemma 4 / Qwen3-VL / YuE2 的旧表述），**不修改历史记录**；发生冲突时以 docs/13 的复核结论为准。

---

## 3. 数据文件索引（`data/`）

| 文件 | 大小 | 内容 | 消费方 |
|---|---:|---|---|
| `shotlist.json` | 33,310 B | **唯一事实来源**：`meta`（24 镜、18 句、2675 帧、111.4583 s、`gen_len=8n+1` 规则）、`keyframe_prompt_suffix`（STYLE）、`keyframe_negative_prompt`（NEG）、`shot_prompt_prefix`、`shot_negative_prompt`、`shot_prompt_audio_suffix`、`shots[24]`（`index/id/start_s/end_s/target_frames/gen_len/kf_seed/kf_seconds/ltx_seed/ltx_refine_seed/ltx_seconds/scene/motion/lyrics_ids/lyrics_text`）、`lyrics[18]`（`id/main/accent/start/end` 等） | 04/05/06/07/08、本仓库所有时间表 |
| `song01.json` | 5,829 B | 歌名、slug、BPM/调性说明、`style_prompt` 全文、`lyrics_block` 全文、18 句结构、`requested_max_seconds=120`、3 个候选的指标（含 `line_ratios`）、母带 `gain_db/lufs/true_peak_dbtp/lra_lu/format`、试听与 ABC 路径 | 01、03、文档 |
| `model_manifest.json` | 5,260 B | `environment`（硬件、OS、ComfyUI、Python、PyTorch、ffmpeg、Pillow、NumPy、ASR、已装 custom_nodes、模型根提示）+ `models[9]`（name/file/comfyui_subdir/size_bytes/size_gib/sha256/role/params_note/note） | 00、08、09、10 |
| `selection_candidates.json` | 8,874 B | 选型的结构化数据（图像 11 模型档位与耗时、视频 4 模型、音乐 4+3、YuE2 与候选对比等） | 02 |
| `license_inventory.json` | 2026-12-27 新增 | 逐项许可登记（机器可读）：9 个 Production 权重、选型池音乐/图像/视频模型、工具链、字体、内容来源；含 `status`（free_commercial / conditional / noncommercial / unverified）、条件与来源 URL | 09、13、License 摘要 |
| `original_outputs.sha256` | 6,452 B | 原项目 **53 个原始产物**的 SHA-256（见 §4） | 10、校验脚本/人工核对 |

---

## 4. 原始产物 SHA-256（`data/original_outputs.sha256`，53 条）

清单格式为 `sha256␠␠相对路径`，相对路径以原项目父目录（`Desktop\video\` 的位置，路径中不再含用户名）为根：

| 类别 | 数量 | 原始路径模式 | 说明 |
|---|---:|---|---|
| 关键帧 PNG | 24 | `MV_山风跑过的地方_20261217/关键帧/s01.png … s24.png` | Qwen 原始 1920×1088 PNG（仓库只带 JPG 副本） |
| LTX 镜头 MP4 | 24 | `MV_山风跑过的地方_20261217/镜头视频/s01.mp4 … s24.mp4` | 原始 1920×1088 LTX 输出（含环境声） |
| 底片 | 1 | `MV_山风跑过的地方_20261217/剪辑中间件/base_timeline.mp4` | 2675 帧、无音轨 |
| **成片** | 1 | `MV_山风跑过的地方_20261217/成片/山风跑过的地方_MV_1080p.mp4` | **`10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8`**（252,892,526 B） |
| 母带 | 2 | `山野民谣_五首_20261217/成稿/01_山风跑过的地方.flac` / `.mp3` | FLAC `5d314dc264a9602a2e3fcd0c3f0389b2509678a484cdb4f5b690ffcbce4b034b`；MP3 `a9d2215e…` |
| 原始候选 | 1 | `山野民谣_五首_20261217/音乐/s01_seed20262001.flac` | `ae587fd41b7055d0907348282da89c3b6fe3a5862f7e1f216953ed680682d4ee`（未加增益的 YuE2 原始渲染） |
| **合计** | **53** | — | 24 + 24 + 1 + 1 + 2 + 1 = 53 ✓ |

**自己核对的方法**（有原项目文件时）：

```powershell
# 在 .\video\ 目录（两份原项目文件夹的上一级）执行；路径需按清单原样
Get-FileHash -Algorithm SHA256 -LiteralPath ".\MV_山风跑过的地方_20261217\成片\山风跑过的地方_MV_1080p.mp4"
# 对照 data/original_outputs.sha256 中对应行
```

```bash
# Linux/macOS
sha256sum -c local-ai-lyrics-song-music-mv-pipeline/songs/01-shanfeng-mv/data/original_outputs.sha256
```

**无需原始大文件即可核对的三个锚点**（已在仓库里的产物）：
- 母带 FLAC `assets/audio/song01_final.flac` → SHA-256 应等于 `5d314dc2…4b034b`；
- 母带 MP3 `assets/audio/song01_final.mp3` → `a9d2215e…`；
- 仓库内 `records/verification/selftest_20261227.json` 记录了用仓库脚本重跑得到成片 SHA `10d5ca20…46a8f8`，与 `original_outputs.sha256` 成片行一致。

---

## 5. 脱敏规则

原始项目路径包含本机用户名与个人目录。整理入库时做了**纯文本路径替换，不改任何数值/时间/哈希**：

| 原始路径形态 | 仓库中替换为 |
|---|---|
| `C:\Users\<user>\Desktop\video\MV_山风跑过的地方_20261217\…` | `<MV_PROJECT>\…`（或文档中相对/中文目录名） |
| `C:\Users\<user>\Desktop\video\山野民谣_五首_20261217\…` | `<FOLK_PROJECT>\…` |
| `C:\comfyui\output\…`（ComfyUI 输出根） | `<COMFYUI_ROOT>\…`（或 `<COMFYUI_OUT>\…`） |
| ComfyUI 安装目录 | `<COMFYUI_DIR>`（脚本里由 `config.py` 解析） |

- 清单位置名（如 `records/mv/kf_log.jsonl` 的 `file/source` 字段）已脱敏为 `<MV_PROJECT>\…` / `<COMFYUI_ROOT>\…`；
- `records/mv/final_verify.json` 的 `file` 与 `ffmpeg_probe` 首两行同样替换为 `<MV_PROJECT>\…`；
- 选型评测原文只做了路径占位符替换，评测数字/描述未改；
- 打包时全仓库 grep 检查：不出现本机用户名、不出现 `C:\Users\` 绝对用户路径（`C:\Windows\Fonts` 与 `C:\comfyui` 属于公共默认路径，保留）；如发现遗漏以 `records/original_notes/` 为准可重新脱敏。

---

## 6. 原始流水线迭代史（按时间线，从记录中还原）

| 时间 | 事件 | 证据 |
|---|---|---|
| 2026-12-16 | **选型评测日**：11 个图像模型 99 张（1024²，3 主题 × 3 seed）；4 个视频模型同首帧约 5 s；4 个免费商用器乐模型 30 s；3 个可商用带人声模型约 1 分钟；LTX-2.5 两阶段 4K 压测（直出 502.1 s vs 分阶段 290.8 s / 506.3 s） | `records/selection/` 五份报告；目录日期 `20261216` |
| 2026-12-17（更早） | 前作 4K MV《云阶雪未归》完成：验证 Qwen-Image 2.1 关键帧 + LTX-2.5 两阶段工作流 + 自研字幕引擎路线，并留下 Qwen 许可核对记录 | `records/original_notes/制作说明_云阶雪未归_MV.md` |
| 2026-12-17 **15:33–15:51** | 批量生成「山野民谣 · 五首」：s01 三候选 15:33:47 / 15:34:29 / 15:35:11；s03 三候选 15:37:34–15:38:46；s04 三候选 15:39:18–15:40:33；s05 三候选 15:41:11–15:42:32；s02 因 112 s 截断，15:49:42–15:50:59 追加 3 个 120 s 候选 | `records/music/song_records.json` 的 `time` 字段；`records/music/abc/` 文件名 |
| 2026-12-17 当天 | 进行 ASR 逐句质检（18 候选）+ 母带（5 首线性增益至 ≈−16 LUFS） | `records/music/asr_summary.json`、`mastering.json`、`asr.log` |
| 2026-12-17 当天 | 为《山风跑过的地方》设计 24 镜时间轴与中英文提示词；Qwen 出 24 张关键帧（800.5 s）→ LTX 出 24 段镜头（3619.1 s）→ ffmpeg 裁切拼接（34.9 s）→ 逐帧字幕合成 + 编码 | `records/mv/kf_log.jsonl`、`shots_log.jsonl`、`base_timeline.json`、`final_render.json` |
| 2026-12-17 **17:36:42** | 成片渲染完成（`render_seconds=243.1`、252,892,526 B）→ 08/09 质检通过 | `final_render.json` 的 `timestamp`、`final_verify.json` |
| 2026-12-27 | 本仓库整理：资产打包、脱敏、可移植脚本、文档；自检复跑 02、03、overlay 冒烟与 07→08→09 **逐字节复现成片** | `records/verification/selftest_20261227.json` |

**原始流水线里几次重要迭代（与选型/筛选有关的“重做”）**：
1. **s01 短版 → 18 句完整版**：先写 10 句短版试了 3 seed（时长 74.88–89.12 s，`drafts_asr_summary_short_10lines.json`），因不到 1.5 分钟且内容偏少弃用，改为 Verse1+Chorus+Verse2+Chorus+Outro 五段式 18 句。
2. **s02 112 s 截断 → 120 s 重抽**：前 3 个候选（20262011–13）全部卡在 112.0 s 整、尾句被切，且 20262011/13 真峰值 +0.06/+0.01 临界削波；提高 `max_duration` 到 120 s 追加 20262014–16 后选 20262014（120.0 s、末词 110.26 s、avg 0.764、cov 0.857）。
3. **s05 18 句唱不完 → 删 Outro 两句**：选定的 20262041 在 120 s 内只唱到 110.9 s，18 句提示词下覆盖率仅 0.312；最终以 16 句收束（`song_records.json` 保留当时送入的 18 句原文，最终版歌词见 `说明_山野民谣五首.md`）。
4. **s04 时长不足淘汰**：20262031 只出 102.16 s（请求 112 s）且末词 101.64 s；20262032 TP +0.29 削波；最终 20262033（109.56 s、cov 0.857）。
5. **s01 三候选**：20262002（avg 0.518、cov 0.333、TP +0.12 削波）与 20262003（avg 0.462、cov 0.389、首词 28.36 s）淘汰，选定 20262001（avg 0.716、cov 0.833、−14.53/−0.51 → 母带 −16.00/−1.98）。

---

## 7. 与原始制作说明的映射（改了哪些名、内容去哪了）

| 原始文档章节/内容 | 对应本仓库位置 | 整理时的处理 |
|---|---|---|
| `制作说明_山风跑过的地方_MV.md` §1 成片规格与校验 | [07 §3](07-assembly-and-qc.md)、`records/mv/final_verify.json` | 原样数字；路径脱敏 |
| 同 §2 歌曲与歌词、18 句显示区间 | [03](03-music-yue2.md)、[06 §3.1](06-subtitles-overlay.md) | 歌词与区间来自 `shots_data.py`（引擎实际值）；原说明表里 L04 结束写 26.59、L05 写 31.74 是“有效显示终点”口径，本仓库统一列出 `shots_data` 的 `start/end` 并说明 `eff_end` 规则 |
| 同 §3 模型与工具清单 | [02](02-model-selection.md)、[04](04-keyframes-qwen-image.md)、[05](05-video-ltx25.md) | 参数逐项核对一致 |
| 同 §4 字幕引擎细节 | [06](06-subtitles-overlay.md) | 补写了引擎源码里逐字函数、调色板数值、粒子/风/片头片尾参数（原说明只给概述） |
| 同 §5 逐镜耗时表 | [04 §4](04-keyframes-qwen-image.md)、[05 §4](05-video-ltx25.md)、`data/shotlist.json` | 原表 24 镜逐项拷贝，并加 `gen_len`/双 seed 列 |
| 同 §6–§8（质检、运行、局限） | [07](07-assembly-and-qc.md)、[11](11-faq-troubleshooting.md) | 补入 2026-12-27 自检记录与字节级复现证据 |
| `说明_山野民谣五首.md`（五首词曲/ASR/母带） | [03](03-music-yue2.md)、`records/music/` | 作为歌曲侧主要一手依据；所有候选指标与 `asr_summary.json` 一致 |
| `制作说明_云阶雪未归_MV.md`（前作/许可核对） | [02](02-model-selection.md)、[09](09-licenses-and-compliance.md) | 用于说明技术路线来源与 Qwen 许可“此前核对”记录 |

**“整理版”相对原脚本改了什么（可移植化，不改算法）**：

| 文件 | 改动 | 验证 |
|---|---|---|
| `config.py`（新增） | 统一解析输出根、ComfyUI 目录/URL、ffmpeg、字体、ASR 包/模型目录；环境变量 > `config.local.json` > 默认 | 00 预检通过 |
| `shots_data.py` | 原样拷贝（24 镜 + 18 句 + 常量） | 与 `data/shotlist.json` 一致 |
| `overlay_engine.py` | 原文件仅改两处：头部 `import config` 取字体与 ASR 路径；`load_char_times(asr_json=None)` 增加可选参数 | 独立冒烟 6 点 MAE 1.28–2.08/255；端到端 07→09 逐字节一致 |
| `01_gen_song_yue2.py` | 原生成脚本：ComfyUI 地址/输出目录/ffmpeg 改从 `config` 读取；从 `data/song01.json` 载入歌曲定义 | 本次未重跑（原项目日志）；参数/节点与原脚本逐字核对 |
| `02_check_song_asr.py` | 增加 `ASR_PKGS`/`<COMFYUI_DIR>/_tools/_asr_pkgs` 自动加入 `sys.path`；路径来自 `config`；其余算法不变 | **已实跑通过** |
| `03_master_song.py` | 默认输入 `outputs/music/s01_seed20262001.flac`，支持 `--src`；输出到 `outputs/audio/`；ffmpeg 路径来自 `config` | **已实跑，输出 FLAC 与仓库母带同 SHA-256** |
| `04_gen_keyframes.py` / `05_gen_shots.py` | 地址/目录/ffmpeg 来自 `config`；输出目录结构改为 `outputs/keyframes`、`outputs/shots`；05 的关键帧输入从 `outputs/keyframes` 拷入 `COMFYUI_DIR/input` | 本次未重跑（原项目日志）；工作流节点/参数逐字保留 |
| `06_build_base.py` | 路径来自 `config`；断言与日志格式不变 | 逻辑与原脚本一致；端到端复跑以原始 base 作为 07 输入 |
| `07_composite_final.py` | 母带/ASR/字体/输出路径来自 `config`；ffmpeg 管道与 x264/AAC 参数逐字不变 | **已实跑：221.2 s，输出与原始成片同 SHA-256** |
| `08_make_deliverables.py` / `09_verify_final.py` | 路径来自 `config`；09 新增 `matches_reference_sha256` 参考比对字段 | **已实跑：08 DONE、09 ALL_OK** |
| `run_all.ps1` / `run_all.sh` / `requirements.txt` / `config.example.json` | 新增封装 runner 与依赖清单 | 本次自检以直接命令运行各脚本 |

> 文件差异的外在原因：原项目的脚本与环境里写死了本机绝对路径；整理版把它们全部收拢到 `config.py`，并把原项目目录结构映射为 `outputs/{music,audio,keyframes,shots,edit,final,qa,records}`。**任何生成算法、提示词、seed、采样参数、编码参数都没有改**——这也是 07→09 能逐字节复现成片的原因。

---

## 8. 如何自己逐条核对数字（3 分钟版）

```powershell
# ① 成片档案：直接看已脱敏的最终校验 JSON
Get-Content records\mv\final_verify.json -Encoding UTF8

# ② 24 镜关键帧日志：应为 24 行、seed 202618200..202618223、总耗时 800.5 s
python -c "import json;L=[json.loads(x) for x in open('records/mv/kf_log.jsonl',encoding='utf-8')];print(len(L), sum(x['seconds'] for x in L), L[0]['seed'], L[-1]['seed'])"

# ③ 24 镜 LTX 日志：应为 24 行、总耗时 3619.1 s、gen_len 合计 2760
python -c "import json;L=[json.loads(x) for x in open('records/mv/shots_log.jsonl',encoding='utf-8')];print(len(L), round(sum(x['seconds'] for x in L),1), sum(x['length'] for x in L))"

# ④ 帧数账本：target_frames 合计 2675；gen_len 合计 2760
python -c "import json;d=json.load(open('data/shotlist.json',encoding='utf-8'));print(sum(s['target_frames'] for s in d['shots']), sum(s['gen_len'] for s in d['shots']), len(d['shots']), len(d['lyrics']))"

# ⑤ 歌曲 18 候选与 s01 三候选
python -c "import json;d=json.load(open('records/music/asr_summary.json',encoding='utf-8'));print(len(d)); [print(x['base'],x['duration'],x['avg_ratio'],x['coverage'],x['lufs'],x['tp']) for x in d if x['song_id']=='s01']"
```

预期输出分别与 [07 §3](07-assembly-and-qc.md)、[04 §4](04-keyframes-qwen-image.md)、[05 §4](05-video-ltx25.md)、[03 §3.2](03-music-yue2.md) 的数字一致。

---

## 9. 溯源声明与已知不一致

- **已核对一致**：成片大小/帧数/响度/哈希（`final_verify.json` vs 原说明 vs 本次自检）；关键帧与 LTX 24 镜耗时（日志 vs 原说明表 vs `shotlist.json`）；歌曲 18 候选指标（`asr_summary.json` vs `song01.json` vs 原说明）；模型 9 个文件大小/SHA-256（`model_manifest.json` vs 原机文件实测）。
- **口径说明**：
  - 06 步的“成片帧数”`target_frames` 合计 2675，而 05 的 `gen_len` 合计 2760——多出的 85 帧是 `8n+1` 约束的余量，被 06 裁掉，不是不一致。
  - 02 对“母带 FLAC”重跑 ASR 得 avg 0.714 / cov 0.722，与原始 `asr_summary.json`（未加增益的原始候选，0.716 / 0.833）有细微差异：ASR 对音量/编码敏感，且覆盖率阈值 0.6 附近的句子会翻转；不影响选定的 20262001 与字幕时间轴（字幕固定用原始 `asr_s01_seed20262001.json`）。
  - `records/mv/asr_s01_seed20262001.json` 与 `records/music/asr_s01_seed20262001.json` 内容相同（同一文件两处留档）；`reproduce/` 下不再保留重复副本，`config.py` 按 `outputs/records → records/music` 查找。
  - 文档中“原机/原始成片”耗时来自 2026-12-17 记录；“本次自检/复核”耗时（如 07 的 221.2 s）来自 2026-12-27 复跑，两者都保留，不互相覆盖。
- **未验证/未重跑**：01/04/05 的 ComfyUI 重新推理（原因见 [`records/verification/selftest_20261227.json`](../records/verification/selftest_20261227.json) 的 `not_rerun`）；其它显卡/操作系统上的生成速度；除 RTX 5090 Laptop 24 GB 外的显存表现。
- **更正记录**：`docs/02` 初稿曾把 LTX 逐镜速度写成 “0.62–1.53 s/帧”，按 `shots_log.jsonl` 实算为 1.23–1.53 s/帧（均值 1.31），已在 [02 §2.2](02-model-selection.md) 与 [05 §4](05-video-ltx25.md) 更正；`04/05` 节点数按实际工作流为 8 / 30 个。