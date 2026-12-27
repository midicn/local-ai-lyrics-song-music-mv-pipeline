# 《山风跑过的地方》· 全本地模型 MV 生产流水线

> 🏠 **总仓首页**：[local-ai-lyrics-song-music-mv-pipeline](../../README.md) · [English 首页](../../README.en.md) · [本歌曲英文速览](README.en.md)
> 你正在看的是总仓第 **01** 首演示歌曲 `songs/01-shanfeng-mv/` 的完整制作过程页。

> **一支 111.46 秒的纯风景民谣 MV，从 18 句歌词到 1080p 成片，全程只在本机 RTX 5090 Laptop 24 GB 上完成——没有调用任何在线模型、云 API 或第三方素材。**
> 这首歌的目录不是只放成片，而是把整条流水线的**每一步、每一个模型、每一个参数、每一次选型对比、每一条提示词、每一个 seed、每一份生成日志**都摊开，让你能原样复现，也能按自己的题材改造。

![《山风跑过的地方》封面](assets/preview/cover.jpg)

**先看/先听**：[▶ 720p 成片预览（21 MB，带完整音轨与字幕）](assets/preview/preview_720p.mp4) · [🎵 母带 FLAC](assets/audio/song01_final.flac) · [🎞 24 镜分镜总览](assets/preview/storyboard_24.jpg) · [🖼 成片 20 帧总览](assets/preview/final_frames_20.jpg)

| 成片规格 | 实测值 |
|---|---|
| 画面 | 1920×1080（16:9）· 24 fps · 2675 帧 · 111.458 s（1:51.46） |
| 视频编码 | H.264 High · yuv420p · ~17.95 Mbps（libx264 preset slow · CRF 15） |
| 音频 | AAC-LC · 48 kHz 立体声 · 192 kbps · 综合响度 **−16.0 LUFS** · 真峰值 −1.9 dBTP · LRA 6.5 LU |
| 结构 | 片头 0–8.9 s → 18 句歌词 / 24 个纯风景镜头 → 片尾 109.8–111.5 s |
| 原始成片 | 252,892,526 字节（241.2 MiB）· SHA-256 `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8` |
| 本仓库里的版本 | 720p 预览 21 MB + 24 张关键帧 JPG + 音频 + 全部日志/脚本/数据（原始 1080p 成片与 24 段镜头未入库，原因见 [docs/12](docs/12-publish-to-github.md)） |

> [!NOTE]
> 本仓库内的所有音频/图像/日志路径均已脱敏；原始成片、原始 PNG 关键帧、原始 LTX 镜头与中间件保留在作者本机 `Desktop\video\MV_山风跑过的地方_20261217\`，仓库内的 `data/original_outputs.sha256` 记录了它们的 SHA-256，可逐字节核对。

---

## 一图看懂整条流水线

![全流程总览](assets/diagrams/pipeline_overview.svg)

```mermaid
flowchart LR
    A["① 歌词 + 曲式<br/>原创 18 句"] --> B["② YuE2-3B INT8<br/>歌曲 111.44 s"]
    B --> C["ASR 逐句质检<br/>3 个 seed 选 1"]
    C --> D["③ 分镜<br/>24 镜 / 18 句"]
    D --> E["④ Qwen-Image 2.1 Base<br/>24 张 1920×1088 关键帧"]
    E --> F["⑤ LTX-2.5 22B NVFP4<br/>24 段 1920×1088 镜头"]
    F --> G["⑥ 裁切 1920×1080<br/>精确截帧 + 拼接 base"]
    G --> H["⑦ PIL 逐帧字幕引擎<br/>+ ffmpeg 编码 + 母带歌曲"]
    H --> I["⑧ 成片 111.458 s<br/>2675 帧 · −16.0 LUFS"]
```

**实测总耗时（RTX 5090 Laptop 24 GB · ComfyUI 0.49.1 · Windows）**

| 阶段 | 模型 / 工具 | 实测耗时 | 占比 |
|---|---|---:|---:|
| 歌曲（1 次推理；另 2 个候选不计） | YuE2-3B INT8 | 36.1 s | — |
| 24 张关键帧（1920×1088 · 25 步） | Qwen-Image 2.1 Base INT8 | **800.5 s ≈ 13.3 min** | 17.0% |
| 24 段镜头（960×544 → 1920×1088） | LTX-2.5 22B distilled NVFP4 | **3619.1 s ≈ 60.3 min** | 77.0% |
| 裁切 / 精确截帧 / 拼接 base timeline | ffmpeg | 34.9 s | 0.7% |
| 逐帧字幕合成 + H.264/AAC 编码 | Python/PIL + ffmpeg | **243.1 s ≈ 4.05 min** | 5.2% |
| 封面 / 预览 / 分镜总览 / 抽帧校验（08） | PIL + ffmpeg ebur128 | ≈ 30 s（原说明约数） | 另计 |
| **04→07 画面生成 + 合成合计** | | **≈ 4698 s ≈ 78.3 min** | 100% |

> 不含：08 质检物料（≈30 s，另计后约 78.8 min）、写词、写提示词、写脚本、ASR 质检、抽帧人工复核，以及 5 首歌 × 3 seed 的批量试稿（18 个候选，单个 21–39 s）。逐分钟账单见 [docs/01](docs/01-overview.md)，每步数字与原始日志一一对应。

---

## 用了哪些模型，最终怎么选的？

四个环节、四个本地模型；选型不是拍脑袋，而是 2026-12-16 做过一整轮**同题同 seed 横评**后的结果。完整评测原文与全部数据在 [docs/02-model-selection.md](docs/02-model-selection.md) 与 [`records/selection/`](records/selection/)。

| 环节 | 最终采用 | 关键配置 | 同题对比结果（为什么是它） | 许可提醒 |
|---|---|---|---|---|
| 🎵 歌曲 | **YuE2-3B INT8**（`yue2_3b_int8_convrot.safetensors`，3.69 GiB） | full 模式：ABC 谱 → 音乐+人声；32 步 dpm_2/sgm_uniform；cfg 1.0；3 seed 出稿后用 ASR 选 1 | 支持「风格 + 歌词 → ABC 曲谱 → 1分50秒–2分钟完整歌曲」，可批量出 3 个 seed 做可量化筛选（逐句 LCS + 覆盖率 + 首尾词时间 + 响度/削波）；3 个可商用备选（MiniMax Music 3 / ACE Music V1 Flash / ACE-Step 1.5 XL Turbo）仅作对照，未进入本案出稿 | CC BY-NC 4.0 + 个人创作者许可（个人输出可变现，公司需授权；[13](docs/13-license-inventory.md)） |
| 🖼 关键帧 | **Qwen-Image 2.1 Base INT8**（6.76 GiB）+ Qwen3-VL 8B INT8（8.71 GiB）+ VAE BF16 | 纯文本条件 `images={}`；1920×1088；25 步；euler/simple；cfg 1.0；`seed = 202618200 + (镜号−1)` | 11 个图像模型 × 3 主题 × 3 seed = **99 张**同题横评：**唯一 S 档**（细节、纹理结构、跨 seed 一致性最好）；速度 13.6 s/张排中游；Turbo 5.3 s 为速度备选；本 MV 风景 1080p 实测 32.1–36.4 s/张 | **Qwen Research License（仅研究/评估，不商用）**；Qwen3-VL 上游 Apache-2.0 |
| 🎬 镜头 | **LTX-2.5 22B distilled NVFP4**（17.44 GiB）+ Gemma 4 12B INT8（14.32 GiB）+ 视频/音频 VAE + ×2 潜空间放大器 | 首帧条件；960×544 8 步基座 → 潜空间 ×2 → 1920×1088 3 步精修；24 fps；`gen_len = 8n+1`；`seed = 202618300 + 镜号×7`（精修 +1） | 4 个视频模型同关键帧/同提示词 5 秒实测：LTX 92.5 s 且脸部最稳；MiniMax H3 220.4 s 动作近乎静态；FastH3 214.3 s 后段脸部漂移；Wan2.2 111.5 s 但只有 832×480@16fps。另做 4K 压测：两阶段 4K 比直出 4K 快 42%（本片未用 4K） | LTX-2.x 社区许可（年营收 < 1000 万美元可免费商用，有条件）；**Gemma 4 为 Apache-2.0** |
| ✍️ 字幕 / 包装 | **自研 `overlay_engine.py`**（Python 3 + Pillow + NumPy） | 逐帧 RGBA 合成：片头 7 字回弹、18 句逐字点亮、金色手绘下划线、13 种线稿图标、30 光尘 + 11 花瓣 + 风线、片尾字卡 | 不用普通 ASS：需要逐字弹性入场、渐变描边辉光、手绘金线、图标与粒子；已核对 6 个时间点，与原始成片单帧平均绝对误差仅 1.3–2.1/255（见 [docs/06](docs/06-subtitles-overlay.md)） | 代码 MIT；字体不随仓库分发（Windows 系统楷体/雅黑）；商业版换 OFL 字体 |
| 🔧 合成 | **ffmpeg 9.0.2**（imageio-ffmpeg） | 裁上下各 4 px；libx264 slow CRF 15；AAC 192k；首 0.70 s 淡入 / 末 0.46 s 淡出 | — | 本机 gyan.dev 构建为 GPLv3；输出不受 GPL 约束，重分发二进制才需守 GPL |

> **许可细节看专页**：每个模型/工具/字体的逐项授权、输出授权链、营收/地域/标注条件，以及“下一支内容如何选**完全免费商用**模型”（2026-12-27 复核），见 **[docs/13-license-inventory.md](docs/13-license-inventory.md)** 与 [`data/license_inventory.json`](data/license_inventory.json)。

---

## 九步复现：一条命令不少，也可以只跑一半

```
01_gen_song_yue2.py  →  02_check_song_asr.py  →  03_master_song.py  →  04_gen_keyframes.py  →  05_gen_shots.py
                                                                                                      ↓
   09_verify_final.py  ←  08_make_deliverables.py  ←  07_composite_final.py  ←  06_build_base.py
```

| 步 | 脚本（`reproduce/`） | 输入 → 输出 | 实测耗时 | 详解 |
|---|---|---|---|---:|
| 00 | `00_preflight.py` | 检查 Python 依赖 / ffmpeg / 字体 / 9 个模型权重 / ComfyUI 是否在线 | 数秒 | [docs/08](docs/08-reproduce-step-by-step.md) |
| 01 | `01_gen_song_yue2.py` | `data/song01.json` → `outputs/music/s01_seed*.flac` + ABC 谱 | 36.1 s / seed | [docs/03](docs/03-music-yue2.md) |
| 02 | `02_check_song_asr.py` | 候选 FLAC → ASR 逐词时间戳 JSON + LCS/覆盖率/响度汇总 | CPU 分钟级 / 首 | [docs/03](docs/03-music-yue2.md) |
| 03 | `03_master_song.py` | 选定 FLAC → 线性增益 −1.47 dB → `01_山风跑过的地方.flac/.mp3` | 秒级 | [docs/03](docs/03-music-yue2.md) |
| 04 | `04_gen_keyframes.py` | `shots_data.py` 24 个 scene → `outputs/keyframes/sXX.png` | **800.5 s**（32.1–36.4 s/张） | [docs/04](docs/04-keyframes-qwen-image.md) |
| 05 | `05_gen_shots.py` | 24 关键帧 + 24 个 motion → `outputs/shots/sXX.mp4` | **3619.1 s**（54.4–331.3 s/镜） | [docs/05](docs/05-video-ltx25.md) |
| 06 | `06_build_base.py` | 24 镜头 → 裁 1920×1080 → 精确截帧 → `base_timeline.mp4` | **34.9 s** | [docs/07](docs/07-assembly-and-qc.md) |
| 07 | `07_composite_final.py` | base + 字幕引擎 + 母带 → `山风跑过的地方_MV_1080p.mp4` | **243.1 s**（约 11 fps） | [docs/06](docs/06-subtitles-overlay.md) / [docs/07](docs/07-assembly-and-qc.md) |
| 08 | `08_make_deliverables.py` | 成片 → 封面 / 20 帧预览 / 24 镜总览 / 字幕 6 帧 / `final_verify.json` | 数十秒 | [docs/07](docs/07-assembly-and-qc.md) |
| 09 | `09_verify_final.py` | 成片 → 帧数 2675 / 响度 / 真峰值 / 流信息 / SHA-256 独立校验 | 数秒 | [docs/07](docs/07-assembly-and-qc.md) |

**三种复现姿势**（详见 [docs/08-reproduce-step-by-step.md](docs/08-reproduce-step-by-step.md)）：

1. **只看结果**：点开 [720p 预览](assets/preview/preview_720p.mp4)、听 [母带](assets/audio/song01_final.flac)、翻 [24 镜分镜](assets/preview/storyboard_24.jpg)，不需要装任何东西。
2. **复用歌曲，只复现画面（约 78 分钟）**：仓库已带母带 FLAC 与 ASR 逐词时间戳；装好 ComfyUI + 三个模型（Qwen-Image 2.1 / LTX-2.5 / 其文本编码器与 VAE）后，从 `00 → 04 → 05 → 06 → 07 → 08 → 09` 跑。
3. **从零全流程（约 80 分钟 + 5 首歌试稿另计）**：再加上 YuE2-3B，从 `01` 跑到 `09`；`02` 会重新选出同一个 seed 20262001。

```bash
# 0) 安装依赖（核心只需要 Pillow + numpy；02 需要 faster-whisper；ffmpeg 可系统路径或 imageio-ffmpeg）
python -m pip install -r reproduce/requirements.txt
python reproduce/00_preflight.py

# 1) 方式 A：复用仓库母带与 ASR 记录，只从关键帧开始（最常用）
python reproduce/04_gen_keyframes.py        # 24 张关键帧，约 13.3 分钟
python reproduce/05_gen_shots.py            # 24 段镜头，约 60.3 分钟
python reproduce/06_build_base.py           # 裁切 + 精确截帧 + 拼接，约 35 秒
python reproduce/07_composite_final.py      # 逐帧字幕 + 编码，约 4 分钟
python reproduce/08_make_deliverables.py
python reproduce/09_verify_final.py

# 2) 方式 B：从歌曲 seed 重新生成（三选一，再 ASR 质检 + 母带）
python reproduce/01_gen_song_yue2.py
python reproduce/02_check_song_asr.py
python reproduce/03_master_song.py

# 或者用封装脚本（Windows / Linux）
./reproduce/run_all.ps1 -Steps "04,05,06,07,08,09"
./reproduce/run_all.sh 04 05 06 07 08 09
```

环境变量：`COMFYUI_URL`、`COMFYUI_DIR`、`FFMPEG`、`SIMKAI_FONT`、`MSYH_FONT`、`MSYHBD_FONT`、`SHANFENG_OUTPUTS`；也可以复制 `reproduce/config.example.json` 为 `reproduce/config.local.json` 填路径。Windows 默认字体路径开箱即用；Linux/macOS 只需把 `SIMKAI_FONT` 指向一个楷体风格的 TTF/TTC（例如 `ukai.ttc` 或 Noto Serif CJK），其余走默认。

---

## 仓库里有什么

```
songs/01-shanfeng-mv/                ← 在总仓中的位置
├─ README.md                         ← 你在这里（歌曲详情页）
├─ README.en.md                      ← 本歌曲英文速览
├─ docs/                             ← 13 篇详细文档（见下）
├─ assets/
│  ├─ preview/                       ← 720p 预览 MP4、3 段 GIF、封面、24 镜总览、20 帧总览、6 帧字幕样式
│  ├─ diagrams/                      ← 3 张 SVG 流程图（总览 / LTX 两阶段 / 24 镜时间轴）
│  ├─ keyframes_jpg/s01–s24.jpg      ← 24 张 Qwen 关键帧（1920×1088 JPEG q88，原始 PNG 不入库）
│  ├─ qa/                            ← 关键帧总览 A/B/C + LTX 镜头抽帧条
│  └─ audio/
│     ├─ song01_final.flac / .mp3    ← 母带（48 kHz / 16-bit FLAC；MP3 320k）
│     ├─ candidates_song01/          ← 3 个 seed 的 192k 试听，用来亲耳听“为什么选 20262001”
│     └─ other_folk_songs/           ← 同专辑另外 4 首成稿 MP3 192k
├─ data/
│  ├─ shotlist.json                  ← 24 镜 × 18 句唯一事实来源（时间、帧数、seed、提示词、歌词、显示区间）
│  ├─ song01.json                    ← 歌曲定义、18 句歌词、3 候选指标、母带数据
│  ├─ model_manifest.json            ← 9 个权重文件名 / 大小 / SHA-256 / 许可 / 对应节点
│  ├─ license_inventory.json         ← 2026-12-27 逐项许可登记（9 权重 + 选型池 + 工具 + 字体，机器可读）
│  ├─ selection_candidates.json      ← 选型数据（11 图像 / 4 视频 / 4+3 音乐模型）
│  └─ original_outputs.sha256        ← 53 个原始产物的 SHA-256（24 关键帧 PNG + 24 镜头 + 中间件 + 成片 + 歌曲）
├─ records/
│  ├─ mv/                            ← kf_log、shots_log、渲染日志、base_timeline、final_render、final_verify、ASR 时间戳
│  ├─ music/                         ← 候选记录（song_records 15 条 + asr_summary 18 条）、母带记录、ABC 谱、原始日志
│  ├─ selection/                     ← 2026-12-16 五份选型评测原文（已脱敏）
│  ├─ original_notes/                ← 三份原始制作说明（山风 MV / 山野民谣五首 / 云阶雪未归）
│  └─ verification/                  ← selftest_20261227.json（本次打包的复跑自检记录）
├─ reproduce/                        ← 可移植脚本：config + shots_data + overlay_engine + 00–09 + run_all + requirements + config.example.json
├─ .gitignore / .gitattributes       ← 排除 outputs/权重/字体/本地配置；统一换行与二进制标记
├─ LICENSE                           ← 代码 MIT
├─ LICENSE-CONTENT.md                ← 内容 CC BY-NC 4.0 + 第三方模型/字体/工具许可
├─ CITATION.cff
└─ PUBLISHING.md                     ← 上传 GitHub 的三种方法（网页拖拽 / git push / gh CLI）
```

### 详细文档

| 文档 | 你会看到什么 |
|---|---|
| [01 · 成片与全流程总览](docs/01-overview.md) | 成片档案、完整时间轴、三张 SVG 图、每个阶段的一句话因果链、系列前作脉络 |
| [02 · 模型选型全过程](docs/02-model-selection.md) | 11 个图像模型 99 张横评原始排名与理由；4 个视频模型 5 秒同题实测；4 个器乐 + 3 个人声模型对比；4K 压测；为什么最终是这 4 个模型；逐项许可矩阵 |
| [03 · 歌曲：YuE2-3B 从歌词到母带](docs/03-music-yue2.md) | 18 句歌词全文与曲式、风格提示词、ComfyUI 9 节点工作流逐节点表、18 个候选筛选（含 s01 三候选逐句 LCS、s02 截断重做、s05 改词）、ASR 对齐算法、母带线性增益、字级时间戳如何变成字幕 |
| [04 · 关键帧：Qwen-Image 2.1 Base](docs/04-keyframes-qwen-image.md) | 从歌词到 24 镜的拆分逻辑、提示词公式（scene + STYLE + NEG）、ComfyUI 8 节点工作流、固定 seed 规则、24 镜参数与耗时总表、**24 条完整 scene 提示词**、QA 方法与结论 |
| [05 · 镜头：LTX-2.5 两阶段图生视频](docs/05-video-ltx25.md) | 30 节点工作流逐节点表、两步 sigmas、帧数公式 8n+1、seed 规则、潜空间 ×2 放大与精修、24 镜 `gen_len` / 耗时表、**24 条完整 motion 提示词**、抽帧质检、4K 测试结论 |
| [06 · 动态字幕与视觉包装引擎](docs/06-subtitles-overlay.md) | 为什么不用 ASS、逐字入场/淡出数学、18 句显示区间、金色手绘线、13 种图标清单、粒子/风线、片头片尾字卡、版式坐标、性能 11 fps、代码结构与冒烟测试结果 |
| [07 · 裁切、拼接、合成与质检](docs/07-assembly-and-qc.md) | 1920×1088→1080 的 4 px 裁切、精确截帧、concat、单遍管道合成、x264/AAC 参数、淡入淡出、帧数/响度/真峰值/哈希校验、已知不足与改进方向 |
| [08 · 从零复现：逐步指南](docs/08-reproduce-step-by-step.md) | 硬件/软件/模型清单与 SHA-256、ComfyUI 0.49.1 与模型目录、配置文件、每步命令与预期输出、对照检查表、耗时与显存、Linux/macOS 注意事项、常见报错 |
| [09 · 许可、合规与发布](docs/09-licenses-and-compliance.md) | 各模型许可要点（2026-12-27 复核）、内容许可 CC BY-NC 4.0、字体、AI 生成标识、商用替代路线、版权风险清单 |
| [10 · 生成记录、证据链与溯源](docs/10-records-and-provenance.md) | 如何逐条核对数字；记录文件索引；原始产物 SHA-256 表；脱敏规则；与原始制作说明的映射；原始流水线的迭代史 |
| [11 · FAQ 与故障排查](docs/11-faq-troubleshooting.md) | OOM、超时、节点缺失、字体/ASR 报错、Windows/Linux 差异、能否换 4K、能否换风格、复现结果不完全一致时怎么判断 |
| [12 · 发布到 GitHub](docs/12-publish-to-github.md) | 仓库已做的发布准备、网页上传 / `git push` / `gh repo create` 三种发布方式、仓库描述与 topics 建议、Git LFS 与 Release 放原始大文件 |
| [13 · 逐项许可清单与“完全免费商用”选型指南](docs/13-license-inventory.md) | **2026-12-27 复核**：每一个权重/工具/字体的许可与条件、成片逐层输出授权链、11 图像 + 4 视频 + 5 音乐模型商用分类、全链路零门槛免费商用组合（ACE-Step + MOSS/SenseNova/Z-Image + Wan2.2 + OFL）、换模型改哪里、九步许可闸门清单与全部原文链接 |

---

## 成片长什么样

**24 镜分镜总览**（Qwen 关键帧 + 时间码 + 对应歌词）：

![24 镜分镜总览](assets/preview/storyboard_24.jpg)

**成片 20 个时间节点**（片头 / 18 句歌词 / 片尾，真实成片抽帧）：

![成片 20 帧总览](assets/preview/final_frames_20.jpg)

**动态字幕 3 连看**（GIF，来自成片真实时间点）：

![片头 3.2–7.2 s](assets/preview/gif_title.gif)

![副歌 L05 27.3–31.3 s](assets/preview/gif_chorus.gif)

![片尾 106.6–110.8 s](assets/preview/gif_outro.gif)

**6 个字幕样式样张**（片头 / 主歌 / 副歌 / 主歌 2 / 尾段 / 片尾）：

![字幕样式 6 帧](assets/preview/subtitle_styles_6.jpg)

**24 镜时间轴 × 18 句歌词**：

![24 镜时间轴](assets/diagrams/timeline_24shots.svg)

---

## 这套流程里最值钱的几个“坑”与经验

- **歌词先定时间，画面后填**：18 句歌词 → ASR 字级时间戳 → 24 镜按秒切分；`target_frames` 是精确时间轴，`gen_len = 8n+1` 是 LTX 约束，二者分离后用 `-frames:v` 精确截帧，保证 2675 帧一帧不差。
- **纯风景 = 把“人物”写进负向词还不够**：`STYLE` 里明确 `no people, no human figures`，`NEG` 里排除 `person, people, human, silhouette, crowd, hands, face`；同时提示词写“远景 / 无人的山野”，24 镜质检逐张确认无人入画。
- **两阶段 LTX 是 24 GB 显存下的最优解**：960×544 8 步定构图与运动 → 潜空间 ×2 → 3 步精修；比直出高分辨率省显存、比直出 4K 快 42%（4K 压测数据）。
- **seed 全部显式、可复现**：关键帧 `202618200+index`、LTX `202618300+index×7`、精修 `+1`、歌曲 3 个 seed 固定；所有提示词写入 `kf_log.jsonl` / `shots_log.jsonl`，无需回看聊天记录。
- **歌曲不做玄学筛选**：同一套 harder 指标（ASR LCS 平均 / 覆盖率 / 首尾词时间 / LUFS / TP）逐候选打分，并把三个候选都留在仓库里让你亲耳对比。
- **字幕不是“字幕”，是逐帧图形程序**：没有用 ASS/字幕轴，每帧实时生成字形渐变 tile、描边、辉光、阴影、下划线、图标与粒子，所以能做出“山风跑过”的呼吸感；同时把 ASR 同音字风险隔离——**时间戳用 ASR，屏幕文字只取原创歌词**。

**如实的局限**：本片 1080p（未做 4K 超分）；LTX 风景运动偏缓慢、以推拉摇移和自然微动为主，没有高速穿梭镜头；YuE2-3B 个别字咬字含糊；本仓库这一版是 **非商用** 许可组合（仓库内容 CC BY-NC 4.0；关键帧 Qwen-Image 2.1 为 Qwen Research License 仅研究/评估；LTX-2.5 为有条件的社区许可；YuE2 对个人创作者与公司规则不同）。商业使用前请读 [docs/09](docs/09-licenses-and-compliance.md) 与 [docs/13](docs/13-license-inventory.md)。

---

## 版权与许可：每一部分归谁、成片能不能商用

> 结论先说：**本仓库这一版不能直接商用。** 免费可做的是**非商业使用**（需署名 + 标明修改）。完整逐项说明见 [docs/13 · 逐项许可清单与“完全免费商用”选型指南](docs/13-license-inventory.md)（2026-12-27 复核）、[LICENSE-CONTENT.md](LICENSE-CONTENT.md) §0/§6 与 [docs/09](docs/09-licenses-and-compliance.md) §0。

| 部分 | 权利来源 / 归属 | 许可 | 能商用吗？ |
|---|---|---|---|
| 复现代码（`reproduce/` 脚本、runner、配置模板） | 本项目作者原创 | **MIT**（[LICENSE](LICENSE)） | ✅ 可以，保留版权与许可声明 |
| 原创歌词、提示词、文档、图表、记录 | 创作者原创，著作权归创作者 | **CC BY-NC 4.0**（仓库对外版本） | ⚠️ 仓库版本仅非商用；创作者本人可另行为自己的原创歌词/文字授权 |
| AI 生成内容：歌曲/人声/母带、关键帧、LTX 镜头、字幕字形像素、成片/预览/GIF/QA 图 | 生成模型输出 + 本项目筛选、剪辑、字幕与合成 | **CC BY-NC 4.0**（[LICENSE-CONTENT.md](LICENSE-CONTENT.md)） | 🚫 本仓库版本不可商用（上游条款另算，见下） |
| 9 个模型权重（不在仓库） | YuE2 / Qwen / LTX / Gemma 等发布方 | 各自许可 | **YuE2-3B**：CC BY-NC 4.0 + Individual Creator Permission（个人创作者可变现输出，公司需商业许可）；**Qwen-Image 2.1 / VAE**：Qwen Research License（仅研究/评估，🔴 不可商用）；**Qwen3-VL 8B**：上游 Apache-2.0；**LTX-2.5**：LTX-2.x 社区许可（年营收 < 1000 万美元有条件免费商用）；**Gemma 4**：Apache-2.0（LTX 打包投影部分按 LTX 条件） |
| 字体 `simkai.ttf` / `msyh.ttc` / `msyhbd.ttc`（不在仓库） | Microsoft / 中易 | Windows 系统字体许可 | 成片中只是渲染后的字形像素；商业版建议换 **Noto Serif/Sans CJK 或霞鹜文楷（OFL 1.1）** 重渲染；不得再分发字体文件 |
| 工具（ComfyUI、PyTorch、ffmpeg、Pillow、NumPy、faster-whisper、imageio-ffmpeg） | 各自开源项目 | 各自许可（不随仓库分发）：ComfyUI **GPL-3.0**；PyTorch BSD-3；ffmpeg 本机构建 **GPLv3**；Pillow HPND；NumPy BSD-3；faster-whisper/Whisper MIT；imageio-ffmpeg BSD-2 | 正常调用不约束输出；重分发 ffmpeg 二进制需守 GPLv3，分发修改版 ComfyUI 需守 GPL-3.0 |
| 外部图库/音乐/真人肖像/图标库 | **未使用** | — | ✅ 原创歌词、纯风景、自绘图标、无真实人物 |
| **最终成片（1080p 与 720p 预览）** | 原创歌词 + MIT 代码 + AI 生成音画 + 字体渲染的混合成果 | **CC BY-NC 4.0** | ❌ **本仓库版本不能直接商用**；免费仅限非商业使用（署名 + 标明修改） |

**成片可以怎么用**

- ✅ **免费、无需再问（非商业）**：个人观看/学习/收藏；非营利转发、非营利放映、公益影展、技术分享、无广告/无付费的个人作品集；注明来源与许可后转载、截图、片段引用；非营利二创（注明修改）。
- ❌ **未获授权不可做**：广告、品牌宣传、带货、电商素材、付费课程/会员、付费下载、客户交付、商业展览/演出、以成片或音频售卖商品/服务、**平台广告分成或创作激励**、品牌合作、商业获客展示；出售/授权母带、歌曲、关键帧、镜头；去掉署名或 AI 标识重新发布。
- ⚠️ **可商用的是代码（MIT），不是成片**；CC BY-NC 4.0 不含 ShareAlike：不强制改编采用同一许可，但改编仍只能非商业、需署名并标明修改。
- 🛠 **为什么本仓库版本不能商用（4 个叠加原因）**：① 仓库内容统一按 CC BY-NC 4.0 发布；② 24 张关键帧来自 Qwen-Image 2.1（Qwen Research License，仅研究/评估）；③ Windows 系统字体；④ LTX-2.5 为有条件免费商用，YuE2 对公司主体仍需授权（个人创作者可依 2026-09-16 的个人创作者许可变现输出）。
- 🟢 **下一支内容想“完全免费商用、零门槛”**：用 **ACE-Step 1.5 XL Turbo（MIT）+ MOSS Image-SFT / SenseNova U1.6 / Z-Image Turbo（均 Apache-2.0）+ Wan2.2 I2V 14B（Apache-2.0）+ Noto CJK / 霞鹜文楷（OFL 1.1）+ MIT 脚本**；具体对比、条件与九步许可闸门见 [docs/13 §4](docs/13-license-inventory.md)。
- 🛠 **想让现有成片商用**：① **换关键帧 + 字体重做（推荐）**——个人创作者可在个人许可下保留 YuE2 音乐，公司需换 ACE-Step 或取得 YuE2 授权；LTX 年营收 < 1000 万美元可按条件用，否则买授权或换 Wan2.2；② **逐项取得授权**——Qwen 商业许可、YuE2 公司许可、LTX 超门槛授权、字体确认或重渲染；旧 NC 素材一律不能混入新商业版。
- 📌 **版权提示**：本项目没有转让原创歌词/文字/代码的著作权，只是在仓库中许可他人按 MIT 或 CC BY-NC 4.0 使用；纯 AI 生成内容在各国能否取得独占著作权存在差异，仓库不宣称对其拥有可自由再许可的完整版权。本段为许可记录整理（2026-12-27 复核），不是法律意见，以官方最新条款为准。

- **运行环境**：ComfyUI 0.49.1 · PyTorch 2.15.0+cu132 · ffmpeg 9.0.2 · Pillow 13.0.0 · NumPy 2.5.5 · faster-whisper small。
- 全流程离线运行，**没有调用任何在线模型、云 API 或外部图片/音乐素材**；歌词为原创，画面为纯风景、无真实人物肖像。

> 本仓库是 2026-12-17 原项目的**整理与可移植复现版**：所有数字与说法均可在 `records/`、`data/` 与 `records/original_notes/` 中交叉核对。有出入时以记录文件为准。