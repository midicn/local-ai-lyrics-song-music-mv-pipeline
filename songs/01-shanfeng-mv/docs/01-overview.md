# 01 · 成片与全流程总览

> 这一页回答三个问题：**做出来的是什么？整条流水线长什么样？每个阶段为什么这样设计？**
> 更细的参数、提示词、日志与代码，都在后续各专题文档与 `records/` 里。

---

## 1. 成片档案

| 项目 | 实测值 | 核对来源 |
|---|---|---|
| 片名 | 《山风跑过的地方》 | — |
| 类型 | 纯风景 · 民谣 MV（无人物、无对白、无旁白） | `data/shotlist.json` |
| 时长 / 帧数 | **111.458 s（1 分 51.46 秒）/ 2675 帧** | `records/mv/final_verify.json` |
| 画面 | 1920×1080（16:9）· 24 fps · 逐行 · H.264 High · yuv420p · ~17.95 Mbps | 同上 + `ffmpeg -i` |
| 音频 | AAC-LC · 48 kHz · 立体声 · ~194 kbps · **−16.0 LUFS / −1.9 dBTP / LRA 6.5 LU** | 同上（ebur128 实测） |
| 母带歌曲 | 《山风跑过的地方》111.44 s · FLAC 48 kHz / 16-bit · −16.00 LUFS / −1.98 dBTP | `records/music/mastering.json` |
| 编码设置 | libx264 preset slow · CRF 15 · High@L4.2 · g=48 · bf=2；AAC 192k；首 0.70 s 淡入、末 0.46 s 淡出 | `reproduce/07_composite_final.py` |
| 原始成片 | 252,892,526 字节（241.2 MiB） | `records/mv/final_verify.json` |
| 原始 SHA-256 | `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8` | 同上 |
| 画面构成 | 24 个镜头：1 片头 + 18 句歌词 + 2 段纯风景间奏（共 4 镜）+ 2 尾段 + 1 片尾 | `data/shotlist.json` |
| 仓库预览版 | 1280×720 · H.264 CRF 29 · AAC 112k · 21 MB（仅用于 GitHub 内快速浏览） | `assets/preview/preview_720p.mp4` |

> **为什么仓库不放 1080p 原始成片？** GitHub 单文件硬上限 100 MB，原始成片 241 MiB 会被拒收；24 张原始 PNG 关键帧（约 100 MB）与 24 段 LTX 镜头（约 170 MB）同理。仓库保留 720p 预览 + 关键帧 JPG + 全部日志/脚本/数据；原始大文件可通过 Release / Git LFS 托管（见 [docs/12](12-publish-to-github.md)）。`data/original_outputs.sha256` 记录了 53 个原始文件的 SHA-256，便于核对。

---

## 2. 整条流水线

![全流程总览](../assets/diagrams/pipeline_overview.svg)

### 2.1 一条因果链（从输入到成片）

| 阶段 | 输入 | 做了什么 | 输出 | 实测耗时 |
|---|---|---|---|---:|
| ① 词曲与分镜 | 原创 18 句歌词 | 定 5 段曲式（Verse1 4 + Chorus 4 + Verse2 4 + Chorus 4 + Outro 2）；按歌词与间奏把全片切成 24 镜；为每镜写 `scene`（静态画面）与 `motion`（运动）两段英文提示词 | `data/song01.json`、`data/shotlist.json`（源：`reproduce/shots_data.py`） | 人工 / 脚本，不计入机时 |
| ② 歌曲生成 | 风格提示 + 歌词 + 3 个 seed | 本地 **YuE2-3B INT8** 在 ComfyUI 里走 `YuE2GenerateABC → YuE2GenerateMusic → KSampler (32 步) → VAEDecodeAudio`；每个 seed 出一首 1 分 51 秒完整歌曲 + ABC 曲谱 | 3 个候选 FLAC + ABC + 逐词 ASR JSON | 36.1 s（seed 20262001） |
| ③ 筛选与母带 | 3 个候选 FLAC | faster-whisper small 逐句核对歌词：18 句的字符级 LCS、≥0.6 覆盖率、首/尾词时间、LUFS/真峰值；选 **seed 20262001**；纯线性增益 −1.47 dB | 母带 FLAC（−16.00 LUFS / −1.98 dBTP）+ MP3 320k | ASR ~1 min / 首；母带 ~8 s |
| ④ 关键帧 | 24 条 `scene` | 本地 **Qwen-Image 2.1 Base INT8** + Qwen3-VL 8B 文本编码，纯文本条件（`images={}`，不用参考图）；1920×1088、25 步、euler/simple、cfg 1.0；`seed = 202618200 + 镜号−1` | 24 张 `s01.png … s24.png`（1920×1088） | **800.5 s ≈ 13.3 min**（32.1–36.4 s/张） |
| ⑤ 镜头 | 24 张关键帧 + 24 条 `motion` | 本地 **LTX-2.5 22B distilled NVFP4** + Gemma 4 12B 文本编码；首帧条件；960×544 8 步基座 → `LTXVLatentUpsampler` ×2 → 1920×1088 3 步精修 → Tiled VAE 解码；24 fps；`gen_len = 8n+1`；`seed = 202618300 + 镜号×7`（精修 seed+1） | 24 段 `s01.mp4 … s24.mp4`（1920×1088，含 LTX 原生环境音） | **3619.1 s ≈ 60.3 min**（54.4–331.3 s/镜，均 1.31 s/帧） |
| ⑥ 裁切拼接 | 24 段镜头 | 1920×1088 上下各裁 4 px → 1920×1080；按 `target_frames` 精确 `-frames:v` 截帧；`-c copy` 无损拼接 | `base_timeline.mp4`（2675 帧，纯视频，约 290 MB） | **34.9 s** |
| ⑦ 逐帧合成与封装 | `base_timeline.mp4` + 母带 FLAC + 逐词 ASR JSON | `overlay_engine.py` 逐帧渲染 RGBA 图层（片头 / 标题 / 18 句逐字歌词 / 手绘金线 / 图标 / 粒子 / 风线 / 片尾）；`Image.alpha_composite` 叠到 base 帧；RGB 管道送入 ffmpeg，加淡入淡出、编码 x264 + AAC 并封装 | `山风跑过的地方_MV_1080p.mp4` | **243.1 s ≈ 4.05 min**（≈11.1 fps） |
| ⑧ 质检与交付 | 成片 | 抽 20 个节点帧、封面、24 镜总览、6 帧字幕样式；ebur128 与帧数校验；SHA-256 | 5 张交付图 + `final_verify.json` | ≈ 30 s |

**机时合计**：04→07 主体 800.5 + 3619.1 + 34.9 + 243.1 = **4697.6 s ≈ 78.3 min**（MV 画面生成 + 合成）；加 08 质检物料（≈30 s）约 **4728 s ≈ 78.8 min**；再加歌曲 1 次推理（36.1 s）与母带/ASR 约 70 s，约 **80.6 min**。08 的 ≈30 s 来自原始说明的约数（本次自检未单独计时）。没有计入：歌词/提示词/脚本开发、5 首歌 18 个候选的批量试稿、人工抽帧复核。

### 2.2 硬件与运行环境（本机实测）

| 项 | 值 |
|---|---|
| GPU | NVIDIA GeForce RTX 5090 Laptop · 24 GB VRAM（单卡串行） |
| 内存 | 32 GB RAM |
| 系统 | Windows（PowerShell） |
| ComfyUI | **0.49.1**（内置 `nodes_yue2.py`、Qwen-Image 节点、LTX 2.5 节点与 upsampler 节点；另装 ComfyUI-LTXVideo / ComfyUI-GGUF / ComfyUI-Manager，本流程未依赖自定义节点） |
| Python | 3.13.14（ComfyUI venv） |
| PyTorch | 2.15.0+cu132 |
| ffmpeg | 9.0.2（imageio-ffmpeg 自带 `ffmpeg-win-x86_64-v9.0.2.exe`） |
| 图像/数值 | Pillow 13.0.0 · NumPy 2.5.5 |
| 质检 ASR | faster-whisper **small** · CPU · int8（只做质检和字级时间戳，不参与生成） |
| 模型权重 | 9 个 `.safetensors` 文件，合计约 54.4 GiB（清单与 SHA-256 见 [docs/08](08-reproduce-step-by-step.md)） |

> 生成任务必须**串行**：同一时刻只跑一个重 GPU 任务（关键帧或 LTX 或其它超分都不并行）。原因：24 GB 显存刚好够 LTX 两步 1920×1088 流水线；并行会 OOM。第 07 步字幕合成是 CPU 任务（约 11 fps），与 GPU 无关。

---

## 3. 111.458 秒里到底发生了什么

![24 镜时间轴 × 18 句歌词](../assets/diagrams/timeline_24shots.svg)

| 段落 | 时间 | 镜号 | 歌词 / 作用 | 视觉主线 |
|---|---|---|---|---|
| 片头 | 0.0–8.9 s | s01 | 片名《山风跑过的地方》+ 副标 + 署名 | 黎明日出、层叠青山、谷间云海；7 个 164 px 大字逐字回弹 |
| 主歌 1 | 8.9–26.5 s | s02–s05 | L01–L04：清晨山梁 → 草叶露珠 → 松林晨雾 → 山溪村庄 | 青青山脊、微距露珠、松林斜光、溪水与炊烟 |
| 副歌 1 | 26.5–45.0 s | s06–s09 | L05–L08：山风野花 → 白云落在肩上 → 追风草坡 → 把烦恼丢在山那边 | 高山野花草甸、低云漫过山肩、金色草坡草浪、山顶俯瞰云海 |
| 器乐间奏 ① | 45.0–55.1 s | s10–s11 | 10.1 s 无歌词，只保留光尘/花瓣/风线 | 阳光河谷与蜿蜒溪流 → 野花蝴蝶微距 |
| 主歌 2 | 55.1–72.7 s | s12–s15 | L09–L12：麦浪 → 布谷鸟 → 摘叶吹哨 → 小跑惊起花香 | 金色麦浪、绿树飞鸟、逆光透叶、野花小径 |
| 副歌 2 | 72.7–91.0 s | s16–s19 | L13–L16：重复副歌 | 野花坡仰拍、云海漫山脊、金色草坡航拍、高空河谷云影 |
| 桥段 / 间奏 ② | 91.0–101.3 s | s20–s21 | 10.2 s 无歌词 | 层山日落下晚霞飞鸟 → 山间池塘晚霞倒影 |
| 尾段 | 101.3–109.8 s | s22–s23 | L17–L18：黄昏石上 → 远处牧铃回家乡 | 池塘金色涟漪睡莲 → 暮色山村暖灯、羊群铜铃 |
| 片尾 | 109.8–111.46 s | s24 | 「山风跑过的地方」+「—— 完 ——」+ AI 生成标识 | 暮色转星空、群山剪影；末尾 0.46 s 淡出 |

更细的每镜帧数、seed、耗时与提示词表见 [docs/04](04-keyframes-qwen-image.md) 与 [docs/05](05-video-ltx25.md)。

---

## 4. 三张图，看懂核心设计

### 4.1 LTX-2.5 两阶段图生视频

![LTX-2.5 两阶段工作流](../assets/diagrams/ltx_two_stage.svg)

- **为什么两阶段**：24 GB 显存下直接生成 1920×1088 视频既慢又容易 OOM；先在 960×544 用 8 步把运动与构图定下来（8 个 sigma 衰减步），再潜空间 ×2 放大到 1920×1088 用 3 步精修细节。实测平均 1.31 s/帧。
- **为什么生成长度大于取用帧数**：LTX 要求 `length = 8n+1`，同时必须 ≥ 该镜在时间轴上的 `target_frames`。脚本自动向上取到最近的 `8n+1`，第 06 步再用 `-frames:v target_frames` 截掉多余尾帧。
- **原生环境音为什么不要**：LTX 2.5 会同步生成风声鸟鸣音轨（`LTXVAudioVAEDecode → CreateVideo`），但成片音轨是 YuE2 母带歌曲；原镜头里的音轨保留在 `outputs/shots/sXX.mp4` 里，合成时 `-an` 丢弃，只取画面。

### 4.2 24 镜 × 18 句歌词的“两套时间”

| 时间体系 | 来源 | 用途 |
|---|---|---|
| 镜头时间轴 | `shots_data.py`：`target_frames` 逐镜累加（24 fps，合计 2675 帧） | 截帧、拼接、分镜总览、片头/片尾起止 |
| 歌词显示时间 | `shots_data.py` 的 `LYRICS`（`start / end`）；字级入场时间来自 ASR 的 18 个句子各字 `start/end` | 每句的入场、逐字点亮、强调金线、退场 |
| 歌词唱词时间（ASR） | `records/music/asr_s01_seed20262001.json`，先过滤 `start ≥ 8 s` 且不含 "Zither"/"Har" 的器乐误识段，再与 18 句逐一配对 | 逐字入场 `t_enter = max(L.start + 0.02, t_sung − 0.20)`；`t_ul` 从强调句第一个字前 0.02 s 开始扫金线 |

两者**故意解耦**：镜头可以比一句歌词长或短（例如副歌一句对应 1–2 镜），字幕引擎只认自己的时间表；改画面不会动字幕，改歌词时间也不会动帧数。

---

## 5. 项目由来：它站在哪些实验之上

这条流水线不是一次写成的。2026-12-16 到 12-17 的连续实验直接决定了本片的选型：

1. **2026-12-16 · 图像模型全测**：11 个本地图像模型 × 3 主题 × 3 seed = 99 张同题横评 → Qwen-Image 2.1 Base 唯一 S 档（见 `records/selection/image_model_bench_11models.md`）。
2. **2026-12-16 · 视频模型实测**：4 个本地图生视频模型同关键帧 5 秒对比 → LTX-2.5 综合第一（`records/selection/video_model_bench_4models.md`）。
3. **2026-12-16 · 音乐模型对比**：4 个器乐模型 + 3 个带人声模型同题对比；同时确认多模型许可条件（`records/selection/music_*`）。
4. **2026-12-16 · LTX 4K 本地测试**：直出 4K 与两阶段 4K 对比，峰值显存 23.6 GB（`records/selection/ltx25_4k_test.md`）。
5. **2026-12-16/17 · 前作 MV 积累**：〈雪落无声〉、〈雪落仙途〉、〈跨次元合租〉、〈云阶雪未归〉（4K）等先后验证了本地短剧/MV 流程、Qwen 关键帧、LTX 镜头、逐字字幕引擎与照片超分（`records/original_notes/制作说明_云阶雪未归_MV.md`）。
6. **2026-12-17 · 山野民谣五首**：用 YuE2-3B INT8 批量出了 5 首原创自然民谣，每首 3 个 seed，经 ASR 逐句质检后选稿并母带（`records/original_notes/说明_山野民谣五首.md`）。
7. **2026-12-17 · 本片**：《山风跑过的地方》作为五首之 01，被做成 24 镜纯风景 MV，也就是这个仓库。

---

## 6. 建议的阅读路线

- **只想看结果 / 判断值不值得做**：本页 + 顶部成片预览 + [docs/02](02-model-selection.md) 的选型表。
- **想照着做一遍**：[docs/08](08-reproduce-step-by-step.md) → 按步骤执行 → 对照每步记录。
- **想搞清楚每个参数为什么这么定**：[docs/03](03-music-yue2.md) → [docs/04](04-keyframes-qwen-image.md) → [docs/05](05-video-ltx25.md) → [docs/06](06-subtitles-overlay.md) → [docs/07](07-assembly-and-qc.md)。
- **想商用 / 二次分发**：[docs/09](09-licenses-and-compliance.md) + [docs/13 · 逐项许可与“完全免费商用”选型](13-license-inventory.md) + [LICENSE-CONTENT.md](../LICENSE-CONTENT.md)。
- **想核对“这些数字是真的吗”**：[docs/10](10-records-and-provenance.md) + `data/original_outputs.sha256` + `records/` 原始日志。