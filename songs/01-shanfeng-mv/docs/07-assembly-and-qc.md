# 07 · 组装、成片编码与质检：06 → 07 → 08 → 09

> 流水线最后四步：把 24 个镜头裁成精确帧数并拼成无声时间线（06）→ 逐帧叠字幕/片头片尾并混入母带歌曲编码成片（07）→ 自动抽帧做质检物料与校验 JSON（08）→ 独立复核规格、帧数、响度、SHA-256（09）。
> 脚本：`reproduce/06_build_base.py`、`07_composite_final.py`、`08_make_deliverables.py`、`09_verify_final.py`。

---

## 1. Step 06 · 精确裁切 + 流复制拼接（`base_timeline.mp4`）

**输入**：`outputs/shots/s01.mp4 … s24.mp4`（LTX 输出：1920×1088、24 fps、`gen_len` 帧、带环境声音轨）。
**输出**：`outputs/edit/trim/sXX.mp4`（24 个中间片）→ `outputs/edit/base_timeline.mp4`（无声底片）→ 记录 `outputs/records/base_timeline.json`。

每个镜头执行（`ffmpeg`）：

| 处理 | 参数 | 原因 |
|---|---|---|
| 裁切 | `crop=1920:1080:0:4`（仅当源是 1920×1088） | 1920×1088 → 标准 16:9 1920×1080，上下各去 4 px |
| 精确帧数 | `-frames:v <target_frames>` | `gen_len` 是 8n+1，比成片多 1–7 帧；严格裁到时间轴帧数（24 个目标帧合计 **2675**） |
| 去音轨 | `-an` | LTX 的环境声不用于成片；音轨只由第 03 步母带担任 |
| 帧率 | `-r 24` | 统一时间基 |
| 重编码 | `libx264 -preset fast -crf 13 -pix_fmt yuv420p -g 48 -movflags +faststart` | 中间片走高质量 CRF 13（给 07 最终编码留余量）；g=48 为后续拼接时间基统一 |
| 自检 | 每镜用 `ffmpeg -c copy -f null -` 数帧，必须 `frames == target_frames`，`OK/BAD` 打印；求和 ≠ 2675 直接失败 | 防止拼接错位 |

**拼接**：`ffmpeg -f concat -safe 0 -i concat_list.txt -c copy -movflags +faststart base_timeline.mp4`（流复制、不重编码，逐镜帧数已对齐）。校验 `nbase == 2675`。
**实测**：原机 **34.9 s**（24 镜各重编码 + 拼接 + 数帧）；`records/mv/base_timeline.json` 记录 `frames=2675, fps=24, size=[1920,1080], elapsed_s=34.9`。

---

## 2. Step 07 · 最终合成编码（`山风跑过的地方_MV_1080p.mp4`）

一段 Python 进程内管道（**单遍、不落中间帧**）：

```
ffmpeg 解码 base_timeline.mp4 → rawvideo rgb24 (stdout / 大缓冲区)
  for i in 0..2674:
      t = i / 24
      layer = overlay_engine.render_overlay(t)          # RGBA 1920×1080 透明层
      out   = Image.alpha_composite(base RGBA, layer).convert("RGB")
      写入 ffmpeg 编码器 stdin (rawvideo rgb24)
ffmpeg 编码器（同时读入 songs 母带 FLAC）：
  输入 0: pipe:0 (1920×1080 rgb24 24fps)
  输入 1: outputs/audio/song01_final.flac（或仓库内 assets/audio/song01_final.flac）
  -map 0:v:0 -map 1:a:0
  -vf "fade=t=in:st=0:d=0.70,fade=t=out:st=110.9783:d=0.46"
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high -level 4.2 -r 24 -g 48 -bf 2
  -c:a aac -b:a 192k -ar 48000 -ac 2
  -t 111.4583 -movflags +faststart
  → outputs/final/山风跑过的地方_MV_1080p.mp4
```

**关键参数解释**：

| 参数 | 值 | 说明 |
|---|---|---|
| 输入帧数 | 2675 | 循环 `TOTAL_FRAMES`；解码短读会打印 `DECODE_SHORT` 并中断 |
| 画面淡入 | `fade=t=in:st=0:d=0.70` | 0–0.70 s 从黑渐显，正好早于片头卡 0.70 s 出现 |
| 画面淡出 | `fade=t=out:st=111.4583−0.48=110.978:d=0.46` | 110.98 s 起淡出到结尾 111.458 s；覆盖片尾卡 109.82–111.46 的后半段，歌曲尾奏自然收束 |
| 视频编码 | `libx264 -preset slow -crf 15 -profile:v high -level 4.2 -pix_fmt yuv420p -g 48 -bf 2` | CRF 15 视觉近乎无损但体积可控；High@L4.2 兼容绝大多数播放器/手机；GOP 48（2 s@24fps）、2 个 B 帧 |
| 音频编码 | `aac -b:a 192k -ar 48000 -ac 2` | 立体声 48 kHz AAC-LC 192 kbps；母带 FLAC（−16 LUFS）直接转码，不再做任何处理 |
| 时长锁定 | `-t 111.4583` | 2675/24；画面 111.4583 s，歌曲母带 111.44 s（差 0.02 s 由 AAC 帧对齐/静音补齐） |
| 封装 | MP4, `+faststart` | moov 前置，网络预览秒开 |
| 输出名 | 中文 `山风跑过的地方_MV_1080p.mp4` | 由 `cfg.FINAL_DIR` 决定；Windows/Linux 均可 |

**实测耗时与资源**：原机 **243.1 s**（`records/mv/final_render.json`，`render_seconds=243.1`，`final_render.log` 显示稳态约 11.0–11.2 fps，首帧冷启动 5.6 fps）；渲染环节 CPU 单进程 Pillow + ffmpeg `slow`，内存峰值主要来自 24 帧缓冲管道。

**输出记录**：`outputs/records/final_render.json`（输出路径、帧数、耗时、编码/解码 rc）与 `final_ffmpeg.log`（ffmpeg 日志，原项目里为空文件=无 warning）。

---

## 3. 成片规格（实测，来源 `records/mv/final_verify.json`）

| 项目 | 数值 |
|---|---|
| 文件 | `山风跑过的地方_MV_1080p.mp4` |
| 大小 | **252,892,526 字节**（241.2 MiB） |
| 时长 | **111.4583 s**（容器显示 00:01:51.46） |
| 总码率 | 18,151 kb/s（视频 17,951 kb/s + 音频约 194 kb/s 实测） |
| 视频 | H.264 (High) @ L4.2，yuv420p progressive，**1920×1080**，**24 fps**，**2675 帧**，libx264（Lavc63.1.102） |
| 音频 | AAC-LC，48,000 Hz，stereo，192 kbps（实测 194 kb/s） |
| 综合响度 | **−16.0 LUFS** integrated |
| 响度范围 | LRA 6.5 LU |
| 真峰值 | **−1.9 dBTP** |
| SHA-256 | `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8` |
| 封装 | MP4（isom/iso2/avc1/mp41），faststart |

---

## 4. Step 08 · 质检物料与交付预览（`08_make_deliverables.py`）

从成片与关键帧自动生成（全部在 `outputs/final/`、`outputs/qa/`）：

| 产物 | 做法 | 仓库对应（`assets/`） |
|---|---|---|
| 封面 `封面_山风跑过的地方.jpg` | 抓取 **t=4.80 s**（片头卡完整显示时刻）整帧 1920×1080，JPEG q94 | `assets/preview/cover.jpg` |
| `成片预览_字幕节点.jpg` | 20 个时间点（4.8, 12.04, 16.66, 21.32, 25.80, 31.28, 35.94, 40.54, 44.00, 58.26, 62.90, 67.52, 72.06, 77.44, 82.08, 86.72, 90.14, 105.20, 109.04, 110.9 s）抓帧 → 4×5 接触表 1920×1216，每格标注标签/时间/镜号/歌词 | `assets/preview/final_frames_20.jpg` |
| `分镜总览_24镜.jpg` | 用 24 张关键帧 PNG 做 4×6 分镜表，每格标 sXX、起止时间、该镜覆盖歌词（或“纯风景/器乐间奏”） | `assets/preview/storyboard_24.jpg` |
| `字幕样式预览_6帧.jpg` | 6 个时刻双列 3 行（片头 4.8 / L01 主歌 12.04 / L05 副歌 31.28 / L09 主歌 58.26 / L17 尾段 105.2 / 片尾 110.9 s），每格 960×540 | `assets/preview/subtitle_styles_6.jpg` |
| `qa/final_tXXXXX.jpg` | 20 张 1920×1080 全分辨率质检帧（q93） | 原项目 `质检/`；仓库未打包全尺寸 QA 帧，仅保留 6 张关键帧/LTX 抽帧条 `assets/qa/` |
| `outputs/records/final_verify.json` | 汇总成片大小、帧数、LUFS、LRA、真峰值、SHA-256、ffmpeg probe 前 12 行 | `records/mv/final_verify.json`（已脱敏路径） |

`08` 同时打印一行 `DONE {"size_bytes": …, "frames": …, "integrated_lufs": …, "true_peak_dbtp": …, "sha256": …}` 便于流水线日志检索（本次复跑即输出：`252892526 / 2675 / −16.0 / −1.9 / 10d5ca20…`）。

---

## 5. Step 09 · 独立终检（`09_verify_final.py`）

`09` 不信任前面任何记录，重新对最终 MP4 做 7 项硬检查并写 `outputs/records/final_check.json`（任一失败 `VERIFY_FAILED`、退出码非 0）：

| 检查键 | 判定条件 | 原始成片结果 |
|---|---|---|
| `is_mp4_h264` | ffmpeg 信息含 `Video: h264` | `true` |
| `size_1920x1080` | 含 `1920x1080` | `true` |
| `fps_24` | 含 `24 fps` | `true` |
| `has_aac_audio` | 含 `Audio: aac` | `true` |
| `frames_exact` | 数帧 `== 2675` | `true` |
| `loudness_near_-16` | \|integrated LUFS + 16.0\| ≤ 0.6 | `true`（−16.0） |
| `true_peak_safe` | 真峰值 ≤ −1.0 dBTP | `true`（−1.9） |
| 汇总 | `all_ok = all(checks.values())` | **`ALL_OK`** |
| 参考哈希比对 | `matches_reference_sha256`（与原始成片 SHA-256 比对） | **`true`** |

> 为什么 `09` 比 `08` 更严：08 只做“抽帧看点”，09 是**交付门禁**——只要帧数差 1 帧、响度跑出 ±0.6 LU、真峰值过线或文件损坏，都会非零退出；`matches_reference_sha256` 用于验证本机/本仓库复跑是否与发布成片逐字节一致（见 §6）。

---

## 6. 2026-12-27 打包自检：本仓库脚本**逐字节复现**了原始成片

这是本次整理最硬的一条证据——**把仓库里的可移植脚本和素材当作输入，端到端重跑 07→08→09，输出与 2026-12-17 的原始成片字节级一致**：

| 自检项 | 做法 | 结果 |
|---|---|---|
| `py_compile` | 全部 `reproduce/*.py`（含 00–09、config、shots_data、overlay_engine） | 全部通过 |
| `00_preflight.py` | 检查 Python 包、ffmpeg、字体、ComfyUI 可达性、9 个权重文件与 SHA-256 | 输出 `READY`；9 个权重在模型根目录全部找到且哈希一致；ComfyUI 8188 未启动仅 `WARN`（离线复刻 03/07/08/09 不需要 ComfyUI） |
| `02_check_song_asr.py` | 对母带 FLAC 实跑 faster-whisper small int8 | 通过；avg=0.714、cov=0.722、−16.0 LUFS / −1.98 dBTP（与原始未加增益候选 0.716/0.833 的细微差异属正常，见 [03 §4.3](03-music-yue2.md)） |
| `03_master_song.py` | 用原始 `s01_seed20262001.flac` 重新做母带 | gain=−1.47 dB，−14.53/−0.51 → **−16.00/−1.98**；输出 FLAC 与 `assets/audio/song01_final.flac` **SHA-256 完全相同**（`5d314dc2…4b034b`）；母带可逐字节复现 |
| 叠加引擎冒烟 | 原始 `base_timeline.mp4` 解码帧 + 本仓库 `overlay_engine.py` 在 6 个时刻渲染，与原始成片同刻帧逐像素比 | MAE（/255）：t=4.80 → **1.589**，12.04 → **1.604**，31.28 → **2.078**，58.26 → **1.820**，105.20 → **1.649**，110.90 → **1.278**；肉眼完全一致（差异为 H.264 压缩/编码器版本抖动） |
| **端到端 07→08→09** | 测试目录 `…\shanfeng_build\repo_test_outputs`（仓库外）以硬链接放入原始 `base_timeline.mp4`、原始母带 FLAC、24 张原始关键帧 PNG；用仓库脚本与设定跑 `07_composite_final.py`（输出重定向到测试目录，不污染仓库） | `07`：**221.2 s**（2675 帧，12.1 fps，比原机快 22 s）→ `08`：`DONE size=252892526 frames=2675 LUFS=−16.0 TP=−1.9` → `09`：**`ALL_OK`、`matches_reference_sha256=true`** |
| 复现结论 | 成片大小 / SHA-256 对比 | **252,892,526 字节**、**`10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8`**——与原始成片**逐字节相同** |

> 说明：`03`、`07→08→09` 是真实重跑；`01`（YuE2 生歌）、`04`（Qwen 出图）、`05`（LTX 视频）依赖本地 ComfyUI 服务（本次打包时 8188 未启动），**没有**重新推理；对应脚本是原脚本的逐字可移植移植（仅改路径/配置读取），相关参数与输出记录来自原项目真实日志（`records/mv/kf_log.jsonl`、`shots_log.jsonl`、`records/music/`），且 `00_preflight.py` 已确认 9 个权重文件与 SHA-256 全部就位。若你启动 ComfyUI 后重跑 01/04/05，用相同权重、相同 seed/参数应得到视觉上高度一致的生成物（生成模型在不同驱动/库版本下不保证逐字节相同），再进 03/06/07→09 即可复刻成片流程。

### 6.1 原始项目 90 分钟流水线账本

| 阶段 | 脚本 | 实测耗时 | 占比 |
|---|---|---:|---:|
| 歌曲 3 候选（仅 s01；另 4 首不计入 MV） | 01 | 36.1 + 39.1 + 39.2 s ≈ 114.4 s | — |
| 母带 | 03 | 秒级 | — |
| 关键帧 24 张 | 04 | **800.5 s**（13.3 min） | 17.0% |
| LTX 视频 24 镜 2760 帧 | 05 | **3619.1 s**（60.3 min） | 77.0% |
| 裁切拼接 | 06 | **34.9 s** | 0.7% |
| 最终渲染编码 | 07 | **243.1 s**（4.1 min；复核 221.2 s） | 5.2% |
| 质检物料 + 终检 | 08 + 09 | 数秒–十几秒（抽帧/响度分析） | — |
| **MV 主体合计（04→07）** | — | **≈ 4697.6 s ≈ 78.3 min** | 100% |
| 其中模型生成（04 + 05） | — | **4419.6 s ≈ 73.7 min** | 94.1% |

> 关键结论：**最贵的是 LTX 视频（60 分钟，占生成时间 82%）**；Qwen 出图只占 13 分钟；最后的字幕渲染+编码只要 4 分钟。想省时间优先优化 05（减帧数/降分辨率/换更快的视频模型），而不是抠 06/07。

---

## 7. 复现命令（只做 06→09）

```powershell
# 假设 outputs/shots/s01.mp4 … s24.mp4 已由 05 生成（或你只拿到最终素材，请从 README 的“路线 A / 路线 C”开始）
python reproduce/06_build_base.py
python reproduce/07_composite_final.py
python reproduce/08_make_deliverables.py
python reproduce/09_verify_final.py
```

- **环境变量 `SHANFENG_OUTPUTS`**（见 `reproduce/config.py`）：可把 `outputs/` 指到任意目录（如本次自检用的临时目录），不污染仓库。母带与 ASR 时间戳的解析顺序：`outputs/audio/01_山风跑过的地方.flac` → 仓库内 `assets/audio/song01_final.flac`；`outputs/records/asr_s01_seed20262001.json` → 仓库内 `records/music/asr_s01_seed20262001.json`。**所以只跑 07→09 只需：ffmpeg + Pillow + NumPy + 一份 base_timeline.mp4 + 系统楷体/雅黑字体**；想换歌/换时间戳，把新文件放到 `outputs/` 对应子目录即可。
- **只验证已有成片**：`python 09_verify_final.py`（需成片位于 `FINAL_DIR` 下并命名为 `山风跑过的地方_MV_1080p.mp4`；`FINAL_DIR` 默认 `outputs/final`）。
- **预期日志**：06 打印 24 行 `TRIM sXX … OK` 与 `BASE_DONE frames=2675/2675`；07 打印 `[2675/2675] … ENCODE_DONE rc=0 dec_rc=0 ... size=252892526`；08 打印 `DONE {...}`；09 打印 7 项 `true` 与 `ALL_OK`。

---

## 8. 质检图索引

| 图 | 内容 |
|---|---|
| `assets/preview/final_frames_20.jpg` | 成片 20 个时间点（片头→L01→…→片尾）4×5 拼图 |
| `assets/preview/subtitle_styles_6.jpg` | 6 种字幕时刻特写（片头/主歌1/副歌/主歌2/尾段/片尾） |
| `assets/preview/storyboard_24.jpg` | 24 张关键帧 + 每镜时间与歌词映射 |
| `assets/preview/gif_title.gif`、`gif_chorus.gif`、`gif_outro.gif` | 3 段动态预览（片头 / 副歌 / 尾段+片尾） |
| `assets/qa/kf_sheet_a/b/c.jpg` | 关键帧 24 张分 3 张接触表（QA） |
| `assets/qa/strip_s01_s03.jpg`、`strip_s04_s08.jpg`、`strip_s17_s24.jpg` | LTX 成片抽帧条（首/中/尾帧） |

完整质检通过记录见 `records/verification/`（本次打包自检 JSON）。