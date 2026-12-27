# Local AI Lyrics → Song → Music → MV Pipeline

> **从歌词到成片的本地 AI 音乐 MV 流水线。** 写歌词 → AI 作曲与人声 → 分镜 → 关键帧 → 图生视频 → 字幕包装 → 母带与成片，全程在本机跑完，不调用在线模型、云 API 或第三方素材。
>
> 总仓采用**「一首歌 = 一个子目录 = 一套完整流程」**：每首歌独立保存模型、参数、提示词、seed、日志、选型对比、复现脚本和许可清单。可以直接复现，也可以按自己的题材和商用路线替换模型。

## 🎬 本期演示：《山风跑过的地方》

[![《山风跑过的地方》封面](songs/01-shanfeng-mv/assets/preview/cover.jpg)](songs/01-shanfeng-mv/README.md)

**111.46 秒 · 1920×1080 · 24 fps · 原创中文民谣 · 纯风景 · 全本地模型生成**

**▶ 直接看**：[720p 成片预览（带完整音轨与字幕）](songs/01-shanfeng-mv/assets/preview/preview_720p.mp4) ｜ **🎧 直接听**：[母带 FLAC](songs/01-shanfeng-mv/assets/audio/song01_final.flac) · [MP3 320k](songs/01-shanfeng-mv/assets/audio/song01_final.mp3) ｜ **📖 看它怎么做出来的**：[进入这首歌的完整制作过程页](songs/01-shanfeng-mv/README.md)（[English quick tour](songs/01-shanfeng-mv/README.en.md)） ｜ **🎞 先看画面**：[24 镜分镜总览](songs/01-shanfeng-mv/assets/preview/storyboard_24.jpg) · [成片 20 帧](songs/01-shanfeng-mv/assets/preview/final_frames_20.jpg)

| 项目 | 实测结果 |
|---|---|
| 成片 | 1920×1080 · 24 fps · 2675 帧 · 111.458 s · H.264 High / AAC-LC 48 kHz 192 kbps · **−16.0 LUFS** / −1.9 dBTP |
| 歌曲 | YuE2-3B INT8：18 句原创歌词 + ABC 曲谱 → 1:51.44 完整人声歌曲；3 个 seed 中选定 `20262001`，再经母带增益 −1.47 dB 到 −16.0 LUFS |
| 画面 | 24 张 1920×1088 关键帧（Qwen-Image 2.1 Base INT8，共 800.5 s）→ 24 段 LTX-2.5 两阶段镜头（共 3619.1 s，约 60.3 min）→ PIL 逐帧字幕与 ffmpeg 合成（243.1 s） |
| 总机时 | 04→07 画面生成 + 合成合计 **约 78.3 分钟**（RTX 5090 Laptop 24 GB，不含写词、写提示词、ASR 质检与人工复核） |
| 详情页 | [songs/01-shanfeng-mv/README.md](songs/01-shanfeng-mv/README.md) —— 每一步、每个参数、每条提示词、每个 seed、每份日志和每一个“坑”都在里面 |
| 本片许可结论 | **现有成片不可直接商用**：代码 MIT，但歌曲目录内容为 CC BY-NC 4.0；且关键帧 Qwen-Image 2.1 为 Research License、字体来自 Windows 系统字体、YuE2 与 LTX-2.5 各有商用条件。详见下文[许可](#licenses)与 [docs/13](songs/01-shanfeng-mv/docs/13-license-inventory.md) |

> 仓库内入库的是 720p 预览（约 21 MB）、24 张关键帧 JPG、母带与候选音频、全部脚本/数据/日志/文档。原始 1080p 成片为 252,892,526 字节，超过 GitHub 单文件 100 MB 限制，未入库；其 SHA-256 为 `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8`，记录在 [`data/original_outputs.sha256`](songs/01-shanfeng-mv/data/original_outputs.sha256)，可按歌曲页 [docs/12](songs/01-shanfeng-mv/docs/12-publish-to-github.md) 用 Git LFS 或 Release 补充分发。

---

## 仓库怎么组织：一首歌，一套流程

根目录只保留**中文首页 + 英文首页 + 单一 `songs/` 目录**。每首歌在 `songs/` 下拥有一个独立子目录，目录内自包含整条流程：

```
local-ai-lyrics-song-music-mv-pipeline/
├─ README.md                          ← 本页（中文总仓首页）
├─ README.en.md                       ← 英文总仓首页
└─ songs/
   └─ 01-shanfeng-mv/                 ← 《山风跑过的地方》完整流程（当前唯一演示）
      ├─ README.md / README.en.md     ← 歌曲详情页（点封面进来看到的就是它）
      ├─ LICENSE                       ← MIT（本歌曲目录的代码/脚本）
      ├─ LICENSE-CONTENT.md            ← CC BY-NC 4.0（歌词、文档、图、音、视频、记录）
      ├─ CITATION.cff / PUBLISHING.md
      ├─ docs/                         ← 01–13：总览、选型、各阶段、复现、许可清单、排错
      ├─ assets/                       ← 720p 预览、封面、GIF、分镜图、24 张关键帧、音频、QA 抽帧
      ├─ data/                         ← shotlist、逐镜头提示词、模型清单、候选、许可 JSON、SHA-256 清单
      ├─ records/                      ← 选型评测原始记录、脱敏生成日志、自检结果
      └─ reproduce/                    ← 00–09 脚本 + overlay_engine + run_all.ps1/.sh（从歌词一路重跑到成片）
```

| 编号 | 歌曲 | 时长 / 规格 | 核心模型 | 许可定位 | 入口 |
|---|---|---|---|---|---|
| 01 | 《山风跑过的地方》 | 111.46 s · 1080p · 24 fps | YuE2-3B → Qwen-Image 2.1 Base → LTX-2.5 22B | 代码 MIT；内容 CC BY-NC 4.0（非商用） | [制作过程](songs/01-shanfeng-mv/README.md) · [看 720p](songs/01-shanfeng-mv/assets/preview/preview_720p.mp4) · [听 FLAC](songs/01-shanfeng-mv/assets/audio/song01_final.flac) |

> 为什么是 `songs/` 而不是把每首歌散在根目录：以后每增加一首歌，就新增 `songs/02-<slug>/`；根首页只维护总览、模型部署与许可总表，以及当前推荐演示。若某首歌改用“完全免费商用”模型，它可以在自己的目录里放独立的 `LICENSE-CONTENT.md` 与许可清单，不与 01 的 NC 素材混用。

---

## 我们本地部署了什么环境

| 项 | 版本 / 配置 |
|---|---|
| 主机 | Windows（PowerShell 7）· NVIDIA GeForce RTX 5090 Laptop GPU **24 GB VRAM** · 32 GB RAM · 全流程离线运行 |
| 推理宿主 | ComfyUI **0.49.1**（内置 `nodes_yue2.py`、`nodes_qwen.py`、`nodes_lt.py`、`nodes_lt_upsampler.py` 等节点） |
| Python / 深度学习栈 | Python 3.13.14（ComfyUI venv）· PyTorch 2.15.0+cu132 · CUDA/cuDNN/cuBLAS |
| 权重位置 | `C:\comfyui-models`，通过 ComfyUI `extra_model_paths.yaml` 映射到各模型目录；**权重不随仓库分发** |
| 视频/图像栈 | ffmpeg 9.0.2（imageio-ffmpeg 0.8.2 自带 Windows 构建）· Pillow 13.0.0 · NumPy 2.5.5 |
| 音频质检 | faster-whisper **small**（CPU int8，仅做逐句 ASR 质检与字幕字级对齐） |
| 自定义节点 | 已安装 `ComfyUI-LTXVideo`、`ComfyUI-GGUF`、`ComfyUI-Manager`；最终复现主路径不依赖它们 |

**部署特征**：所有模型都在本机 ComfyUI / Python 进程中完成；生成阶段只连本机 `127.0.0.1:8188`。唯一可能联网的步骤是首次运行 faster-whisper 时下载 small 模型（可提前缓存并设置 `ASR_MODEL_ROOT` 完全离线）。

---

## 已部署的本地模型：位置、能力范围与许可

以下 9 个生产权重均在 RTX 5090 Laptop 24 GB 上实际跑过；文件大小、ComfyUI 子目录与角色见 [`data/model_manifest.json`](songs/01-shanfeng-mv/data/model_manifest.json)。许可为 **2026-12-27 复核口径**，逐项官方来源与完整条款见 [docs/13-license-inventory.md](songs/01-shanfeng-mv/docs/13-license-inventory.md) 与 [`data/license_inventory.json`](songs/01-shanfeng-mv/data/license_inventory.json)。

| # | 模型 | 权重文件 · ComfyUI 子目录 · 大小 | 在本片做什么 / 能力范围 | 许可与商用条件（2026-12-27） |
|---|---|---|---|---|
| 1 | **YuE2-3B INT8** | `yue2_3b_int8_convrot.safetensors` · `models/checkpoints` · 3.69 GiB | 歌词 + 风格提示 → ABC 曲谱 → **完整歌曲（人声 + 伴奏）**；full 模式约 1:50–2:00；本片 32 步、3 个 seed 批量，选 `20262001` 得 111.44 s | **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**：个人创作者可发布/出售/授权/变现输出；公司或商业实体需另取得商业许可。代码 Apache-2.0 |
| 2 | **Qwen-Image 2.1 Base INT8** | `qwen_image_2.1_int8_convrot.safetensors` · `models/diffusion_models` · 6.76 GiB | 纯文本条件 → 关键帧；本片 1920×1088、25 步、24 张，32.1–36.4 s/张；横评 1024×1024 13.6 s/张（S 档） | **Qwen Research License**：仅限研究/评估等非商业用途，不可商用；商用需联系 `model-business@notice.qwencloud.com` |
| 3 | **Qwen3-VL 8B INT8** | `qwen3vl_8b_int8_convrot.safetensors` · `models/text_encoders` · 8.71 GiB | Qwen-Image 2.1 的文本编码器 | 上游 Qwen3-VL-8B-Instruct 为 **Apache-2.0**；打包仓另有 LICENSE 以其为准；**不解除主模型 Research License** |
| 4 | **Qwen-Image 2.1 VAE BF16** | `qwen_image_2.1_vae_bf16.safetensors` · `models/vae` · 0.63 GiB | Qwen-Image 2.1 的 VAE 解码 | 随 Qwen-Image 2.1 发布，按 **Qwen Research License**（非商业） |
| 5 | **LTX-2.5 22B distilled NVFP4** | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors` · `models/diffusion_models` · 17.44 GiB | 首帧图生视频；本片两阶段：960×544 8 步定运动 → 潜空间 ×2 → 1920×1088 3 步精修，24 fps；24 镜平均 1.31 s/帧，54.4–331.3 s/镜 | **LTX-2.x Community License**：年营收（含关联方）**< 1000 万美元**可免费商用（含输出），须遵守 Attachment A（公开传播披露机器生成、不得直接做竞品、不得用于训练竞品/其他模型、不得绕过安全/水印等）；≥ 1000 万美元需付费商业协议；Lightricks 不主张输出所有权。代码 Apache-2.0 |
| 6 | **Gemma 4 12B + LTX proj INT8** | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` · `models/text_encoders` · 14.32 GiB | LTX-2.5 的文本 / 负向条件编码 | Gemma 4 基座为 **Apache-2.0**（Google，2026-04-02）；LTX 专用 proj / 打包部分按 **LTX-2.x Community License** |
| 7 | **LTX-2.5 Video VAE BF16** | `ltx-2.5-video-vae-bf16.safetensors` · `models/vae` · 1.37 GiB | 视频 VAE 解码（`VAEDecodeTiled`，24 GB 显存必需） | **LTX-2.x Community License** |
| 8 | **LTX-2.5 Audio VAE BF16** | `ltx-2.5-audio-vae-bf16.safetensors` · `models/vae` · 0.34 GiB | 与画面同步的环境音潜变量；**已加载但本片成片未采用**（配乐用 YuE2 母带） | **LTX-2.x Community License** |
| 9 | **LTX-2.5 Latent Spatial Upscaler ×2** | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` · `models/latent_upscale_models` · 0.93 GiB | 960×544 → 1920×1088 潜空间 ×2 放大，两阶段流程核心 | **LTX-2.x Community License** |

**其它直接使用的工具与字体**

| 工具 | 版本 | 许可 | 说明 |
|---|---|---|---|
| ComfyUI | 0.49.1 | GPL-3.0 | 本地工作流宿主；通过 HTTP/脚本调用，不影响生成输出许可 |
| Python / PyTorch | 3.13.14 / 2.15.0+cu132 | PSF-2.0 / BSD-3-Clause | CUDA、cuDNN、cuBLAS 为 NVIDIA 专有 EULA，未随仓库分发 |
| Pillow / NumPy | 13.0.0 / 2.5.5 | HPND / BSD-3-Clause | 字幕逐帧合成与数值处理 |
| faster-whisper / Whisper small / CTranslate2 / PyAV | — | MIT / MIT / MIT / BSD-3-Clause | ASR 质检与字级时间戳 |
| ffmpeg | 9.0.2（gyan.dev essentials） | GPLv3（`--enable-gpl --enable-version3`） | 仅命令行调用不约束输出；若再分发该二进制需守 GPLv3；`imageio-ffmpeg` 包装库为 BSD-2-Clause |
| 字幕字体（本片） | `simkai.ttf`、`msyh.ttc`、`msyhbd.ttc` | Windows 系统字体，**不随仓库分发** | 公开/商用请改用 **Noto Serif/Sans CJK** 或 **霞鹜文楷**（SIL OFL 1.1） |

### 能力范围与边界（如实写）

- **能做到**：中文原创歌词 → 1:50–2:00 完整人声民谣歌曲（含 ABC 结构、3 seed 批量与 ASR 量化筛选）→ 24 张纯风景 1080p 关键帧 → 24 段 1080p 24 fps 图生视频镜头 → 逐字/逐句电影感字幕 → 母带处理（−16.00 LUFS / −1.98 dBTP）→ H.264/AAC 1080p 成片；全程本地、离线，单机 24 GB 显存可跑完。
- **型号与画质边界**：本片成片为 1080p；4K 已验证可走「1080p 基座 → 潜空间 ×2 → 4K 3 步精修」，比直出 4K 快约 42%，但 3 秒 4K 需 506.3 s（约 2.8 分钟/秒），整支 111 秒会到 5 小时级，因此本片没上 4K。
- **模型能力边界**：YuE2 中文咬字并非 100% 完美（选定候选 ASR 平均 0.716、覆盖率 0.833，仍需人工听审）；LTX-2.5 的风景运动偏克制、单镜平均 1.31 s/帧；Qwen-Image 2.1 的横评是 1024×1024 人像，不是 1080p 风景 A/B，结论是“同代际细节与跨 seed 稳定性最好”，不是“所有风景必然第一”。
- **素材边界**：本仓库不含原版权重、原始 1080p 成片、24 张原始 PNG 与 24 段原始 LTX 镜头；它们保留在作者本机，仓库提供哈希清单与复现脚本。没有外部图库、采样音乐、真人肖像或图标库；歌词原创、画面纯风景、图表示意自绘 SVG / Pillow 图标。

---

## 我们的模型筛选过程

**筛选原则（按优先级）**：① 必须本地可跑、24 GB 显存能完成整支 1080p MV；② 许可证先过关并逐项记录；③ 同题、同 seed 实测，不接受“听说很强”；④ 质量 > 速度，但速度不能失控；⑤ 可复现——seed、提示词、工作流 JSON、耗时全部留档。完整评测原文与原始数据见 [docs/02-model-selection.md](songs/01-shanfeng-mv/docs/02-model-selection.md) 与 [`records/selection/`](songs/01-shanfeng-mv/records/selection/)。

### 1) 图像模型：11 个本地模型 × 3 主题 × 3 seed = 99 张（2026-12-16）

测试条件：1024×1024，同正向/负向提示词、同 seed（202612161/2/3），3 个主题（古风·汉服美人 / 现代·都市时尚 / 奇幻·精灵公主），耗时含文本编码、采样、VAE 解码与 PNG 保存。**注意：横评题材是人像，本片是纯文本风景，横评用于判断模型代际、细节与跨 seed 稳定性。**

| 档位 | 模型 | 中位耗时 | 许可与商用要点 | 结论 |
|---|---|---:|---|---|
| **S** | **Qwen-Image 2.1 Base（int8，25 步）** | 13.6 s | Qwen Research License —— 仅非商业 | ✅ **本片 24 张关键帧采用**（质量优先，不用 Turbo） |
| A+ | Qwen-Image 2.1 Turbo（int8） | 5.3 s | Qwen Research License —— 仅非商业 | 备选（要快时换 Turbo，但商用路线仍不选） |
| A+ | SenseNova U1.6（8-step LoRA） | 3.1 s | **Apache-2.0** —— 零门槛免费商用 | 商业替代候选；跨 seed 会换脸，需固定 seed / 图生图锁脸 |
| A+ | MOSS Image（int8，25 步） | 18.2 s | **Apache-2.0** —— 零门槛免费商用 | 商业替代候选；商业美颜感强、偏慢，本片纯风景不需要 |
| A | FLUX.3 Klein（NVFP4，15 步） | 7.5 s | 社区许可：年营收 < 500 万美元免费商用，须输出过滤/人工复核/AI 披露；微调与权重分发另需授权 | 未用；跨 seed 漂移明显 |
| A | Krea 2 Turbo（NVFP4，8 步） | 12.1 s | 社区许可：年营收 < 100 万美元免费商用，须按 “Krea 2 [Name]” 命名与过滤义务 | 未用；偏磨皮 AI 感 |
| A/B+ | Z-Image Turbo（NVFP4，8 步） | 4.6 s | **Apache-2.0** —— 零门槛免费商用 | 商业替代候选；4.6 秒一张，偏 CG / 高饱和 |
| A/B+ | MiniMax H3 Image（NVFP4，6 步） | 3.1 s | 社区许可：排除 EU/UK/US/KR；年化营收 > 100 万美元或托管服务需书面许可；界面显示 “MiniMax-H3-Image” | 未用；跨 seed 三张不同的脸 |
| B+ | Fibo 2.0 Dev（int8，30 步） | 31.8 s | **未核对**（不作为商用推荐） | 淘汰（太慢、细节偏软） |
| B | Ming Image 0.1 Design（int8，12 步） | 7.6 s | **未核对**（不作为商用推荐） | 淘汰（风格化过强） |
| 不推荐 | Ideogram 4（int8，20 步） | 27.4 s | 旧版为非商用；另有 Ideogram 4.6 Dev 许可（年营收 < 100 万美元，客户/雇主营收计入，不覆盖 API/托管） | 淘汰（现代主题 3 张全被 safety filter 拦截，且旧版非商用） |

**为什么用 Qwen-Image 2.1 Base**：唯一 S 档，三主题细节、结构、跨 seed 身份一致性最好；已在上一支 4K MV 验证过 16:9 风景关键帧；纯文本条件即可（`images={}`），负向词排除人物与文字，保证 24 张全为纯风景；本片 32.1–36.4 s/张，仅占 MV 总机时 17%。**代价**：它是 Research License，不能直接用于商业成片。

### 2) 视频模型：4 个模型同关键帧、同提示词、约 5 秒实测

测试条件：同一张 1344×768 关键帧、同一提示词、单次约 5 秒，同一台机器顺序跑，耗时含 ComfyUI 全流程（含解码/保存）。

| 模型 | 配置 / 分辨率 / 帧率 | 耗时 | 原生音频 | 许可要点 | 结论 |
|---|---|---:|---|---|---|
| **LTX-2.5 22B** | NVFP4 + 潜空间 ×2，1344×768，121 帧 @24 fps | **92.5 s** | 有 | LTX-2.x Community：年营收（含关联方）< 1000 万美元可免费商用，须守 Attachment A；≥ 1000 万美元需付费协议 | ✅ **采用**：人脸清晰、推进自然、动作丰富、速度/画质第一 |
| Wan2.2 I2V 14B | fp8 high/low 双模型 + 4-step SekoV1 LoRA，832×480，81 帧 @16 fps | 111.5 s | 无 | **基座 Apache-2.0**（零门槛免费商用）；第三方 LoRA 需另核许可 | 零门槛商业路线首选后备；但规格低、脸偏软、无原生音频、仍比 LTX 慢 |
| FastH3 8-step v2 | int8，1344×768，124 帧 @24 fps | 214.3 s | 有 | MiniMax H3 社区许可：排除 EU/UK/US/KR；年营收 < 2000 万美元；界面显示 “MiniMax H3” | 未用：动作略多，但后段脸部轻微变形，无速度优势 |
| MiniMax H3 FL2VA | NVFP4 + 4-step turbo LoRA，1344×768，124 帧 @24 fps | 220.4 s | 有 | 同上（MiniMax H3 社区许可） | 未用：画面稳但动作极保守，耗时约 LTX 2.4 倍 |

**4K 压测**：原生直出 4K（3840×2176，49 帧，8 步）502.1 s；两阶段 4K（1080p 基座 → ×2 潜空间 → 3 步精修）290.8 s，**快 42%** 且细节更清楚；3 秒 4K 需 506.3 s，峰值显存 23.6 GB（贴边未 OOM）。本片为 1080p 成片，未启用 4K 流程。未测项：HunyuanVideo 1.5 720p I2V 已装未跑同题基准；Wan Animate 2 需要姿态/参考视频，不适用单图生视频。

### 3) 音乐模型：4 个器乐 + 3 个带人声横评，最终为什么是 YuE2-3B

- **第一轮器乐（30 秒、同提示词、同 seed 20261220）**：MiniMax Music 3（社区许可，年营收 < 2000 万美元，界面显示 “MiniMax-Music3”）、ACE Music V1 Flash（社区许可，年营收 < 50 万美元，界面显示 “ACE Music” 并链接官网，不得对外提供音乐生成服务）、Stable Audio 3 Medium（Stability 社区许可，年营收 < 100 万美元 + 商用注册 + attribution，T5Gemma 文本编码器受 Gemma Terms 约束）、ACE-Step 1.5 XL Turbo（**MIT**，零门槛商用）。
- **第二轮带人声（同歌词、约 1 分钟、72 BPM A 小调）**：MiniMax Music 3（59.99 s，约 0:17 进人声，偏慢热）、ACE Music V1 Flash（59.96 s，约 0:15 进人声，女声清晰靠前）、ACE-Step 1.5 XL Turbo（60.00 s，0 秒起唱，最紧凑；原 seed 因 26 秒前奏唱不完而换 seed，**MIT 最宽松**）。三版都经本地 ASR 复查唱全 7 句歌词。
- **最终选 YuE2-3B 的理由**：① 结构可控——`YuE2GenerateABC` 先生成 ABC 曲谱，再 `YuE2GenerateMusic` 在 full 模式生成 **约 1 分 50 秒–2 分钟完整歌曲**，不是 60 秒片段；② 可批量出稿 + 可量化筛选——每首歌 3 个 seed，再用 faster-whisper small 做逐句 LCS、覆盖率、首尾词时间、LUFS/真峰值；③ 对“吉他民谣 + 清晰中文咬字 + 短前奏”服从度高：01 号歌 8.98 s 起唱、109.54 s 收尾；④ 完全本地，与画面生成共用一套 ComfyUI。
- **代价与边界**：YuE2 不是“可商用横评冠军”，而是**另一个维度**的选择（当时“山野民谣五首”项目指定、延续上一支 MV 选型）。它的权重是 **CC BY-NC 4.0 + Individual Creator Permission**：个人创作者可商业化输出，**公司/商业实体需另取得商业许可**。另外 ACE-Step 1.5 XL Turbo 只做过 30 s 器乐与约 60 s 人声对比，**尚未做完整 1.5–2 分钟歌**，下一支若要零门槛商用需先补齐长曲测试；它依赖的 planner/embedding（Qwen3-1.7B / Qwen3-Embedding-0.6B）均为 Apache-2.0。

**01 号歌的 seed 选择**：候选 `20262001 / 20262002 / 20262003` 全部留档（试听在 [`assets/audio/candidates_song01/`](songs/01-shanfeng-mv/assets/audio/candidates_song01/)）；最终选 `20262001`：ASR 平均 `0.716`、歌词覆盖率 `0.833`、时长 111.44 s、原始响度 −14.53 LUFS / −0.51 dBTP；母带增益 −1.47 dB 后母带为 −16.00 LUFS / −1.98 dBTP / LRA 6.8（FLAC）。

### 4) 字幕与合成：为什么自研逐帧引擎

没有使用模型，而是自写 **Pillow + NumPy 逐帧字幕引擎**（`reproduce/overlay_engine.py`，MIT）：支持逐字/逐句时间轴、描边/阴影/半透明底、字距缩放、缓动入场与退场、手绘图标与粒子；对比 ffmpeg `drawtext` / ASS，在 6 个时间点抽帧的 MAE 为 1.3–2.1/255，证明逐像素一致。合成 + H.264/AAC 编码共 243.1 s。详见歌曲页 [docs/06](songs/01-shanfeng-mv/docs/06-subtitles-overlay.md)。

---

## 许可总览与商用结论 <a name="licenses"></a>

> 总仓首页这两份 README 的文字按 **CC BY 4.0** 提供（转载/改写请署名 `local-ai-lyrics-song-music-mv-pipeline contributors` 并链接本仓库）。**每个 `songs/<编号>-<slug>/` 目录独立许可**：当前 01 的代码为 MIT（[LICENSE](songs/01-shanfeng-mv/LICENSE)），内容为 CC BY-NC 4.0（[LICENSE-CONTENT.md](songs/01-shanfeng-mv/LICENSE-CONTENT.md)）；未来新歌如果采用完全免费商用模型，可在自己的目录声明新的许可，但**不得混入 01 的 NC 素材**。

### 当前 01 成片：能不能直接商用？

**不能直接商用。** 代码 MIT 只覆盖复现脚本，不改变内容与权重许可；现有成片至少受四层叠加约束：

1. **歌曲目录内容许可 CC BY-NC 4.0**：歌词、提示词、文档、图像、音频、视频、日志与数据均按 CC BY-NC 4.0 对外提供——**非商业目的**可转载/改编（需署名、注明是否修改，不得附加额外限制；不强制同许可，但不是商用许可）。
2. **关键帧 Qwen-Image 2.1 Base / VAE：Qwen Research License**——仅 research / evaluation 等非商业用途；Qwen3-VL 文本编码器上游是 Apache-2.0，但不解除主模型限制。
3. **字体**：本片字幕用了 `simkai.ttf`、`msyh.ttc`、`msyhbd.ttc` 等 Windows 系统字体，字体本身不随仓库分发，也不能想当然随商业成片再分发/商用；要公开或商用，重新用 **Noto Serif/Sans CJK 或霞鹜文楷（OFL 1.1）** 跑字幕引擎。
4. **YuE2 与 LTX-2.5 的条件差异**：YuE2 的 Individual Creator Permission 只覆盖**个人创作者**（可发布/出售/授权/变现输出），**公司/商业实体需先取得商业许可**；LTX-2.5 及其 Gemma4 proj / VAEs / upscaler 按 LTX-2.x Community License，年营收（含关联方）< 1000 万美元可免费商用含输出，但必须遵守 Attachment A（公开传播披露机器生成、不得直接做竞品、不得用于训练竞品/其他模型、不得绕过安全/水印等）；≥ 1000 万美元需付费协议。Gemma 4 基座本身是 Apache-2.0。

### 逐部分许可速查

| 组成 | 当前 01 实际使用 | 许可 | 商用结论 |
|---|---|---|---|
| 复现脚本（`reproduce/`、`overlay_engine.py` 等） | 原创 Python / PowerShell / bash | **MIT** | 可商用、修改、再分发，保留版权与许可声明 |
| 歌词、提示词、文档、分镜、关键帧、音频、成片、数据与记录 | 01 歌曲目录内容 | **CC BY-NC 4.0** | ❌ 不得商业使用；非商业转载需署名 + 注明修改 |
| 音乐 | YuE2-3B INT8 生成（3 选 1 + 母带） | CC BY-NC 4.0 + Individual Creator Permission | 个人创作者重新制作可商用输出；公司/商业实体需 YuE2 商业许可 |
| 关键帧 | Qwen-Image 2.1 Base + Qwen3-VL 8B + Qwen VAE | Research License（主模型/VAE）；Qwen3-VL 上游 Apache-2.0 | ❌ 现成关键帧不可商用；下一首换 Apache-2.0 图像模型 |
| 视频镜头 | LTX-2.5 22B + Gemma 4 12B + Video VAE + Upscaler（Audio VAE 未用于成片） | LTX-2.x Community License；Gemma 4 基座 Apache-2.0 | ⚠️ 年营收（含关联方）< 1000 万美元可免费商用含输出，须守 Attachment A；≥ 1000 万美元需付费协议 |
| 字幕字体 | `simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` | Windows 系统字体（未入库） | ❌ 不要随商业成片再分发；换 OFL 字体重跑 |
| 工具（ComfyUI / ffmpeg / Python / PyTorch / Pillow / NumPy / faster-whisper 等） | 本机命令行/进程调用 | GPL-3.0 / GPLv3 / PSF-2.0 / BSD-3-Clause / HPND / BSD-3-Clause / MIT 等 | 工具本身不改变生成内容许可；若再分发工具二进制需守各自许可（如 ffmpeg GPLv3、ComfyUI GPL-3.0） |

> 完整逐项许可清单（9 个生产权重 + 候选模型池 + 工具 + 字体 + 内容 + 输出授权链 + 九步许可闸门清单 + 官方来源链接）见 [docs/13-license-inventory.md](songs/01-shanfeng-mv/docs/13-license-inventory.md)；合规说明与风险清单见 [docs/09](songs/01-shanfeng-mv/docs/09-licenses-and-compliance.md)；机器可读版本见 [`data/license_inventory.json`](songs/01-shanfeng-mv/data/license_inventory.json)。以上为整理时（2026-12-27）的核对记录，不构成法律意见；正式商用前请以模型官方最新许可为准并咨询法务。

### 下一支歌：三条可选路线

- **🟢 零门槛完全免费商用（推荐给下一支新歌）**：**ACE-Step 1.5 XL Turbo（MIT）** 作曲 → **MOSS Image-SFT / SenseNova U1.6 / Z-Image Turbo（均 Apache-2.0）** 关键帧 → **Wan2.2 I2V 14B（基座 Apache-2.0；第三方 LoRA 另核）** 图生视频 → **Noto Serif/Sans CJK 或霞鹜文楷（OFL 1.1）** 字幕 → **MIT 脚本**。代价：ACE-Step 尚未测 1.5–2 分钟完整长曲；Wan2.2 规格为 832×480@16 fps、脸偏软、无原生音频且较慢，需要按新需求重新调参与实测。
- **🟡 个人创作者有条件免费商用**：保留原创歌词 + YuE2 音乐（Individual Creator Permission 下个人可商业化输出）→ 关键帧换 Apache-2.0 模型 → 字体换 OFL → 视频用 LTX-2.5（年营收含关联方 < 1000 万美元且遵守 Attachment A）或 Wan2.2。**注意**：重新生成一套新画面/新字幕，不要混用 01 目录的 NC 关键帧、文档或成片素材；若以公司/商业实体名义发布，YuE2 仍需单独商业许可。
- **🔴 公司/商业实体**：不要直接用现成 01 成片；请走零门槛路线（ACE-Step + Apache-2.0 图像 + Wan2.2）或分别解决 YuE2、LTX-2.5（若年营收 ≥ 1000 万美元）等商业授权。其他有条件模型（MiniMax Music 3、ACE Music V1 Flash、Stable Audio 3 Medium、FLUX.3 Klein、Krea 2 Turbo、MiniMax H3 系列等）的门槛与标注义务见 [docs/13](songs/01-shanfeng-mv/docs/13-license-inventory.md)。

**换模型改哪里**：按 [docs/13 §4.4](songs/01-shanfeng-mv/docs/13-license-inventory.md) 的对照表改——音乐 `reproduce/01_gen_song_yue2.py`；关键帧 `reproduce/04_gen_keyframes.py` + `data/model_manifest.json`；视频 `reproduce/05_gen_shots.py`；字体用环境变量 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT`（并同步 `reproduce/config.py` 的权重/字体路径）；许可登记改 `data/license_inventory.json` 与 `docs/13`。尽量不动 06–09 下游合成与验证；换任何模型后按 `reproduce/00→09` 重跑并更新本目录的 `data/license_inventory.json` 与 `docs/13`。详细步骤见 [docs/13 §4.4](songs/01-shanfeng-mv/docs/13-license-inventory.md)。

---

## 怎么复现这首《山风跑过的地方》

完整步骤、9 个权重清单、每步预期输出与排错见歌曲页 [docs/08-reproduce-step-by-step.md](songs/01-shanfeng-mv/docs/08-reproduce-step-by-step.md)；一页总览见 [songs/01-shanfeng-mv/README.md](songs/01-shanfeng-mv/README.md)。

```powershell
# 1) 进入第 01 首歌的流程目录（在总仓根目录下执行）
cd songs\01-shanfeng-mv

# 2) 准备 ComfyUI 权重（9 个 .safetensors，约 54.2 GiB）并按 data/model_manifest.json 放入对应目录
#    ComfyUI 启动在 127.0.0.1:8188；Python 依赖：
python -m pip install -r reproduce\requirements.txt

# 3) 逐段运行（顺序 00→09），或一键全跑（脚本只认本目录内的相对结构）
python reproduce\00_preflight.py
python reproduce\01_gen_song_yue2.py
python reproduce\02_check_song_asr.py
python reproduce\03_master_song.py
python reproduce\04_gen_keyframes.py
python reproduce\05_gen_shots.py
python reproduce\06_build_base.py
python reproduce\07_composite_final.py
python reproduce\08_make_deliverables.py
python reproduce\09_verify_final.py

# 或一键（GPU 阶段 01/04/05 需本机 ComfyUI 在线；02/03/06/07/08/09 纯 CPU）
.\reproduce\run_all.ps1      # Linux/macOS/WSL: bash reproduce/run_all.sh
```

> 注意：仓库内的 `reproduce/` 指向原项目 1080p 复现链，**不会**也不需要把 720p 预览当作 1080p 成片；其自检输出为 252,892,526 字节、SHA-256 `10d5ca20…46a8f8`，与 `data/original_outputs.sha256` 一致。

---

## 怎么新增下一首歌

1. 在 `songs/` 下新建 `songs/02-<英文短 slug>/`，复制 01 的骨架（`docs/`、`data/`、`records/`、`reproduce/`、`README.md`、`LICENSE*`），清空 01 专属内容，换成新歌的目录名与 slug。
2. 写原创歌词与主题/分镜，记录到 `data/`；先用候选模型做小规模同题同 seed 横评，把结果写进 `records/selection/`，并把选型结论与许可判断写进 `docs/02`。
3. 按选定的**商用路线**准备权重：零门槛路线优先 ACE-Step 1.5 XL Turbo + Apache-2.0 图像 + Wan2.2 + OFL 字体；如果继续用 YuE2 / LTX / Qwen-Image，要在目录内写清主体与营收条件。
4. 按 `reproduce/00→09` 跑通并生成新歌的 `assets/`（封面、720p 预览、关键帧 JPG、音频、分镜总览）、`records/` 与自检哈希；把原始 1080p 大文件留在本地，用 Release / Git LFS 分发。
5. 给新歌写自己的 `README.md`（详情页必须有看/听入口与完整流程）和 `LICENSE-CONTENT.md`、`docs/13` + `data/license_inventory.json`；**不要复用 01 的 NC 图片/视频/音频/文档**。
6. 回到根目录两份 README，在歌曲表新增一行，并更新首页模型表/许可结论（如果新歌启用了新模型或新许可）。总仓首页始终只保留两份 README + `songs/` 一个目录。

---

## 引用与致谢

- 引用本歌曲项目请使用 [CITATION.cff](songs/01-shanfeng-mv/CITATION.cff)（CFF 1.2.0；作者署名为泛化的 `local-ai-lyrics-song-music-mv-pipeline contributors`，可按需在歌曲目录中替换）。
- 所有路径、日志与记录已脱敏；没有外部图库、采样音乐、真人肖像或第三方图标库，歌词与画面均为本地模型原创生成，示意图为自绘 SVG / Pillow 图标。
- 本仓库不是“AI 一键成片”的封装，而是一份**可核查的工程记录**：每个模型为什么被选中、每个参数为什么这样设、每处许可边界在哪里，都写进了对应歌曲目录的 `docs/`、`data/` 与 `records/`。