# 内容许可与第三方清单（LICENSE-CONTENT）

> 本文件说明本仓库每一部分的**版权归属线索、许可范围**，并汇总所涉第三方模型、工具与字体的许可结论。它是便于理解的摘要，**不是法律意见**；完整条款以官方 LICENSE 原文为准。
> **复核时间**：2026-12-27（整理时重新查阅官方页面与模型卡；原始日志与 2026-12-16/17 的制作说明保留当时口径）。
> **逐项明细、每家模型的原文出处、以及“下一支内容怎么选完全免费商用模型”** 见 [`docs/13-license-inventory.md`](docs/13-license-inventory.md) 与机器可读清单 [`data/license_inventory.json`](data/license_inventory.json)。

---

## 0. 一页速查：哪部分版权/许可是什么，成片能不能商用？

### 0.1 各组成部分

| 组成部分 | 权利来源 / 归属 | 本仓库给出的许可 | 能否单独商用？ | 备注 |
|---|---|---|---|---|
| **复现代码**：`reproduce/` 脚本、runner、配置模板 | 本项目作者原创代码（`overlay_engine.py`、`shots_data.py`、`config.py`、00–09 等） | **MIT**（[`LICENSE`](LICENSE)） | ✅ **可以**（保留版权与许可声明即可） | 不含任何模型权重、字体、ffmpeg 二进制 |
| **原创内容**：18 句歌词及同专辑歌词、分镜与提示词、文档、图表、选型记录、制作说明 | 由创作者（你）原创；著作权归创作者 | **CC BY-NC 4.0**（对外发布版本） | ⚠️ 仓库版本**仅非商用**；创作者本人对自己原创的歌词/文字可另行授权或商用 | AI 辅助生成部分的版权认定因国家/地区而异（见 §0.3） |
| **AI 生成内容**：YuE2 歌曲/人声/母带与候选、Qwen 关键帧、LTX 镜头、字幕字形像素、成片、预览、GIF、封面、QA 图 | 生成模型输出 + 本项目完成筛选、剪辑、字幕与合成；上游条款同时约束 | **CC BY-NC 4.0**（在有权且合规的范围内对外提供） | 🚫 **本仓库版本不可商用** | 上游并不是同一类许可：YuE2 个人输出可变现、公司需授权；Qwen-Image 2.1 仅研究/评估；LTX-2.5 有条件免费商用；详见 §0.4、§6 与 [docs/13](docs/13-license-inventory.md) |
| **9 个模型权重** | 各模型发布方（YuE2 / Qwen / LTX / Gemma 等） | 各自许可（见 §3）；**不随仓库分发** | 不在本仓库；能否商用取决于各自许可 | YuE2：CC BY-NC 4.0 + 个人创作者许可；Qwen-Image 2.1：Qwen Research License；Qwen3-VL 8B 上游 Apache-2.0；LTX-2.5：LTX-2.x Community License（<1000 万美元有条件免费商用）；Gemma 4：Apache-2.0（LTX 打包投影部分按 LTX 条件）；**禁止把权重上传到本仓库或 Release** |
| **字体**：`simkai.ttf`、`msyh.ttc`、`msyhbd.ttc` | Microsoft / 中易等 | Windows 系统字体许可 | ❌ 不随仓库分发；成片中只是渲染后的字形像素 | 商用建议换 OFL 字体（Noto Serif/Sans CJK、霞鹜文楷）并重新渲染；**不要上传字体文件** |
| **工具**：ComfyUI、PyTorch、ffmpeg、Pillow、NumPy、faster-whisper、imageio-ffmpeg 等 | 各自开源项目 | 各自许可（见 §4）：ComfyUI GPL-3.0；PyTorch BSD-3；ffmpeg 本机构建 GPLv3；Pillow HPND；NumPy BSD-3；faster-whisper/Whisper MIT；imageio-ffmpeg BSD-2 | 不随仓库分发；**正常调用不约束成片** | 工具输出不因 GPL 变成 GPL；如再分发 ffmpeg 二进制需守 GPLv3，分发修改版 ComfyUI 需守 GPL-3.0 |
| **外部素材**：图库图片、采样音乐、真人肖像、图标库 | **无** | — | ✅ 全片纯风景、原创歌词、自绘图标，无第三方素材与真实人物肖像 | 见 §5 |
| **最终成片（1080p 与 720p 预览）** | 原创歌词 + 自研代码 + AI 生成音频/画面 + Windows 字体渲染的混合成果 | **CC BY-NC 4.0**（仓库对外唯一许可） | ❌ **本仓库版本不能直接商用** | **可免费非商用**（署名 + 标明修改）；商用路径见 §0.4、§6 与 [docs/13 §4](docs/13-license-inventory.md) |

### 0.2 最终成片：可以怎么用？

**✅ 不用再问、免费可做（非商业）**
- 个人观看、收藏、学习、研究、在非营利前提下转发/分享；
- 非营利放映、非营利影展、学校/社区公益展示、技术分享、无广告/无付费的个人作品集；
- 在注明署名、链接与本许可的前提下，转载、截图、剪辑片段用于非营利介绍；
- 基于成片做非营利二创（如重新剪辑、加字幕、翻译），需注明修改且不得用于商业目的。

**❌ 不可以（未另行取得授权前）**
- 广告、品牌宣传、带货、电商详情/主图、付费课程、会员专享、付费下载；
- 客户项目/商业交付、商业展览/商业演出、以成片或音频作为商品/服务卖点；
- **平台广告分成/创作激励/商业流量变现**、品牌合作、商业推广性质的“作品集获客”；
- 把歌曲/母带/旋律/关键帧/镜头单独出售、授权、入库素材站，或声称是自己原创并禁止他人使用；
- 去掉署名、AI 生成标识与非商用声明后重新发布。

**⚠️ 拿不准的边界**：开源仓库里的**代码（MIT）**可以用于商业项目；**文档里的方法、数字、结论**可以作为参考，但不要把仓库内的歌曲/成片/关键帧/提示词文本原样用于商业交付；商业使用请按 §6 走“换模型重做”或“取得授权”。

### 0.3 版权归谁？三个容易混淆的点

1. **版权与许可不是一回事**：本项目没有把原创歌词/代码的著作权“卖”给任何人，只是在仓库里**许可**他人按 MIT（代码）或 CC BY-NC 4.0（内容）使用。你自己作为创作者，对自己原创的歌词、文字和代码仍可另行商用或授权——但**不能把受上游条款约束的 AI 音频/画面单独授予商业权利**，那部分要服从模型许可。
2. **AI 生成内容不一定有独占著作权**：不同国家对纯 AI 生成内容的版权/邻接权保护差异很大（中国司法实践通常要求有人的实质性智力投入，美国等法域对纯 AI 生成物保护更窄）。所以仓库按保守方式发布：上游模型条款 + 本项目 CC BY-NC 4.0，**不宣称对原始 AI 输出拥有可自由再许可的完整版权**。
3. **署名主体**：为保护隐私，仓库统一使用泛化署名 `local-ai-lyrics-song-music-mv-pipeline contributors`；如你公开账号并希望实名/ID 署名，改 `LICENSE-CONTENT.md` 参考格式、`CITATION.cff` 与 README 即可。

### 0.4 一句话回答“是不是可以完全免费的商用？”

**本仓库现有成片：不可以直接商用。** 但原因要讲准确——**不是“YuE2 一票否决”**，而是四件事叠加：

1. **本仓库的内容许可**：本仓库对外把成片/预览/歌曲/关键帧/QA 图等全部内容统一按 **CC BY-NC 4.0** 发布；第三方从本仓库拿到的版本只能非商业使用。
2. **关键帧是 Qwen-Image 2.1**：主模型、VAE 与整套发布是 **Qwen Research License**（只允许研究/评估等非商业用途）；商用须另向 Qwen 取得商业许可，或换成 Apache-2.0 图像模型重出 24 张。
3. **字幕字体是 Windows 系统字体**：`simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` 不随仓库分发；商业发行前最稳妥是换 OFL 字体重渲染。
4. **音乐与视频是“有条件/分主体”的**：
   - **YuE2-3B**：权重仍是 CC BY-NC 4.0，但官方 `MODEL_LICENSE` 在 **2026-09-16** 加入 **Individual Creator Permission**——**个人创作者**（以个人身份，不是公司）可以发布、分发、出售、授权、变现输出（含交付客户），无需另付费或版税；**公司/商业实体使用权重仍需商业许可**。
   - **LTX-2.5**：**LTX-2.x Community License**，主体及关联方年营收 < 1000 万美元可免费商用（含输出），须遵守 Attachment A 条件（公开传播机器生成披露、不得直接做竞品、不得用于训练竞品/其他模型、不得绕过安全措施等）；≥ 1000 万美元须签付费商业协议。

> **因此**：现有成片不能直接商用；想做商业版，见 §6 的三条路径。想从下一支内容开始选用“完全免费商用（零门槛）”的模型组合，直接看 [docs/13 §4](docs/13-license-inventory.md)：**ACE-Step 1.5 XL Turbo（MIT）+ MOSS Image / SenseNova U1.6 / Z-Image Turbo（Apache-2.0）+ Wan2.2 I2V 14B（Apache-2.0）+ Noto/霞鹜文楷（OFL）+ MIT 脚本**。

---

## 1. 双许可结构（代码 / 内容 / 第三方）

| 范围 | 包含什么 | 许可 | 文件 |
|---|---|---|---|
| **代码** | `reproduce/*.py`、`reproduce/run_all.ps1`、`reproduce/run_all.sh`、`reproduce/config.example.json`、`reproduce/requirements.txt`（以及 `.github/` 下若未来添加的 CI 配置） | **MIT** | [`LICENSE`](LICENSE) |
| **内容** | `docs/`、`data/`、`records/`、`assets/`（关键帧、QA 图、预览视频、GIF、封面、音频、SVG 图）、`README.md`、`README.en.md`、`PUBLISHING.md`、`CITATION.cff`、本文件 | **CC BY-NC 4.0** | 本文件 |
| **第三方模型权重、ComfyUI、ffmpeg、字体等** | **不包含在本仓库**，也不在 Release 中分发 | 各自许可 | 见 §3、§4 与 [docs/13](docs/13-license-inventory.md) |

**一句话**：你可以自由地使用、修改、再分发**代码**（保留 MIT 声明）；对**内容**只能用于**非商业目的**，并需署名、注明修改，且不得附加额外限制。**CC BY-NC 4.0 不含 ShareAlike（相同方式共享）条款**——不强制你以同一许可发布改编，但基于该内容的部分仍须保持非商业并署名；如果你想要 SA，应另行选择 CC BY-NC-SA 4.0（本仓库未使用）。对**模型/工具/字体**请自己遵守其上游许可。

---

## 2. 内容许可：CC BY-NC 4.0

本仓库的内容（除代码外）依据 **[Creative Commons Attribution-NonCommercial 4.0 International（CC BY-NC 4.0）](https://creativecommons.org/licenses/by-nc/4.0/)** 许可，法律全文：<https://creativecommons.org/licenses/by-nc/4.0/legalcode>。

### 2.1 你可以做什么

- **共享**：以任何媒介或格式复制、分发本仓库的内容（例如转载文档、搬运预览、引用关键帧）；
- **改编**：修改、改写、翻译文档，剪辑/重新配乐/二次创作成片与音频，制作衍生作品。

只要遵守以下条件：

1. **署名（BY）**：注明来源为本仓库（建议写出仓库名 `local-ai-lyrics-song-music-mv-pipeline`、作品名《山风跑过的地方》及链接）；
2. **标明修改**：如修改、剪辑、翻译、二创，需说明你改了什么；
3. **非商业（NC）**：不得将内容用于商业目的或获取商业利益——包括但不限于广告、带货、付费课程/会员内容、商业宣传片、客户交付、以内容本身售卖商品或服务、商业平台的分成投放等；
4. **不得附加限制**：不能通过法律条款或技术手段限制他人行使 CC BY-NC 4.0 允许的权利（如 DRM、附加的禁止条款）；
5. **不强制同许可**：CC BY-NC 4.0 不是 ShareAlike；你的改编可以不采用同一许可，但不得授予商业权利（因为原作仅 NC 可用），且必须持续遵守上述署名/非商业/不得附加限制。**最简单稳妥的做法**：非商用改编也沿用 CC BY-NC 4.0 并注明原作。

### 2.2 合理署名的参考格式

- 中文：`《山风跑过的地方》全本地 AI MV（local-ai-lyrics-song-music-mv-pipeline），作者：local-ai-lyrics-song-music-mv-pipeline contributors，许可：CC BY-NC 4.0，来源：<仓库链接>`
- 英文：`"Shanfeng Paoguo De Difang" local AI MV (local-ai-lyrics-song-music-mv-pipeline) by local-ai-lyrics-song-music-mv-pipeline contributors, licensed under CC BY-NC 4.0, source: <repo URL>`

### 2.3 为什么内容用 NC 而不是 CC BY 或 CC0

1. **仓库对外定位与可操作的一致性**：本片含有 Qwen-Image 2.1 关键帧（Research License，仅非商用）与 Windows 字体渲染，把整包内容统一按 CC BY-NC 4.0 发布，是最保守、也最不容易误导下游复用的做法；
2. **关键帧**：Qwen-Image 2.1 Base 的 Qwen Research License 只允许研究/评估等非商业用途；
3. **视频**：LTX-2.5 为 LTX-2.x 社区许可（年营收 < 1000 万美元可免费商用但带条件，≥ 1000 万美元需付费）；仓库统一按更严格的 NC 许可发布，避免误授商业权；
4. **YuE2 的特别说明**：YuE2 官方对“个人创作者输出”给了单独许可，但**公司主体仍需商业授权**；CC BY-NC 4.0 能覆盖所有下游主体，避免“个人行、公司不行”的歧义。若你是个人创作者想做商业版，可另起新版本（见 §6）。

### 2.4 注意区分“代码”和“提示词/数据”

- `reproduce/` 下的脚本（含 `overlay_engine.py`、`shots_data.py`、`config.py` 等）是 MIT；你可以把其中的代码逻辑用于商业项目；
- **但** `reproduce/shots_data.py` 里内嵌的歌词、`scene`/`motion` 提示词文本，以及 `data/shotlist.json`、`data/song01.json` 中的提示词文本、歌词、选型统计与 `docs/` 的说明文字属于**原创内容**（CC BY-NC 4.0）；商用请重写提示词/歌词或仅借鉴方法、自行重测；
- `records/original_notes/` 为原始制作说明的脱敏存档，同样按 CC BY-NC 4.0 提供，仅用于溯源；其中许可表述是 2026-12-16/17 当时口径，最新复核见 [docs/13](docs/13-license-inventory.md)。

---

## 3. 生成模型（9 个权重文件，均不随仓库分发）

> 权重需要你从模型发布方自行获取并遵守其许可；本仓库的 `reproduce/` 脚本只调用你本地部署的权重，不包含也不下载任何权重。以下为 **2026-12-27 复核**；原文出处见 [docs/13 §5](docs/13-license-inventory.md)。

| 模型（文件） | 在本片中的角色 | 2026-12-27 许可结论 | 对本片 / 你的约束 |
|---|---|---|---|
| **YuE2-3B INT8**（`yue2_3b_int8_convrot.safetensors`） | 歌曲 + 人声 + ABC 谱（3 候选） | **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**；代码 Apache-2.0 | ⚠️ **个人创作者**可发布/出售/授权/变现输出（含交付客户），无授权费或版税；**公司/商业实体**使用权重仍需另行取得 YuE2 商业许可；不得再分发权重本身；署名为鼓励非强制；本仓库版本按 CC BY-NC 4.0 |
| **Qwen-Image 2.1 Base INT8**（`qwen_image_2.1_int8_convrot.safetensors`） | 24 张关键帧 | **Qwen Research License Agreement**（只允许 research/evaluation 等非商业用途） | 🚫 不可商用；须另向 `model-business@notice.qwencloud.com` 取得商业许可，或换 Apache-2.0 图像模型重出 |
| **Qwen3-VL 8B INT8**（`qwen3vl_8b_int8_convrot.safetensors`） | Qwen-Image 2.1 文本编码器 | 上游 `Qwen3-VL-8B-Instruct` 为 **Apache-2.0**；Comfy-Org 打包仓若另有 LICENSE 以其为准 | 上游权重本身可商用；但在本片它只是 Qwen-Image 2.1 的条件编码器，**不能解除主模型的 Research License** |
| **Qwen-Image 2.1 VAE BF16**（`qwen_image_2.1_vae_bf16.safetensors`） | 关键帧 VAE 解码 | **Qwen Research License**（随 Qwen-Image 2.1 发布） | 🚫 随主模型；换图像模型时一并替换 |
| **LTX-2.5 22B distilled NVFP4**（`ltx-2.5-22b-distilled-transformer-nvfp4.safetensors`） | 24 段图生视频 | **LTX-2.x Community License**；代码 Apache-2.0 | 🟡 主体及关联方年营收 < 1000 万美元可免费商用（含输出），须守 Attachment A（公开传播机器生成披露、不得做直接竞品、不得训练竞品/其他模型、不得绕过安全/水印等）；≥ 1000 万美元须付费商业协议；Lightricks 不主张用户输出所有权；本仓库按 CC BY-NC 4.0 更保守发布 |
| **Gemma 4 12B**（`gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`） | LTX-2.5 文本编码器 | **Gemma 4 基座 Apache-2.0**；LTX 专用投影/打包部分按 **LTX-2.x Community License** | 🟢 Gemma 4 本身商用友好（保留 Apache 声明）；本文件名含 `with-proj-ltx-2.5`，打包权重按 LTX 条件处理更稳 |
| **LTX-2.5 Video VAE BF16**（`ltx-2.5-video-vae-bf16.safetensors`） | 视频 VAE 解码 | **LTX-2.x Community License** | 同 LTX 条件 |
| **LTX-2.5 Audio VAE BF16**（`ltx-2.5-audio-vae-bf16.safetensors`） | 音频分支（生成的环境声未进成片） | **LTX-2.x Community License** | 已加载但成片未采用，不产生额外输出权利 |
| **LTX-2.5 Latent Spatial Upscaler ×2**（`ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`） | 潜空间 ×2 放大 | **LTX-2.x Community License** | 同 LTX 条件 |

准确文件名、字节数与 SHA-256 见 `data/model_manifest.json`；逐项条款、营收/地域条件与原文链接见 [`docs/13-license-inventory.md`](docs/13-license-inventory.md) §3。

---

## 4. 软件、工具与字体（不随仓库分发）

| 工具 / 字体 | 位置 | 许可（2026-12-27 复核） | 说明 |
|---|---|---|---|
| ComfyUI 0.49.1 | 01/04/05 推理运行时 | **GPL-3.0** | 本仓库不含其代码；仅通过 HTTP API 调用独立进程；不使脚本/工作流/成片变成 GPL 衍生作品；修改并分发 ComfyUI 本身需守 GPL-3.0 |
| PyTorch 2.15.0+cu132 | ComfyUI 后端 | **BSD-3-Clause** | 不随仓库分发 |
| NVIDIA CUDA/cuDNN/cuBLAS | PyTorch cu132 wheel 内置 | NVIDIA 专有 EULA | 不随仓库分发；输出不受约束 |
| ffmpeg 9.0.2（imageio-ffmpeg 自带 gyan.dev essentials 构建） | 02/03/06/07/08 转码、测量、拼接、编码 | **GPLv3**（本机构建 `configuration` 含 `--enable-gpl --enable-version3`；上游主体为 LGPL-2.1+，启用 GPL 组件后整体按 GPLv3 分发） | 仅命令行调用；**输出 MP4/FLAC 不受 GPL 传染**；仓库不打包二进制；如对外分发该构建须守 GPLv3（提供源码/许可/声明） |
| imageio-ffmpeg 0.8.2 | 定位/调用 ffmpeg | 包装库 **BSD-2-Clause**（wheel 内自带 ffmpeg 二进制另按其许可） | 不随仓库分发 |
| Pillow 13.0.0 | 字幕引擎、拼图 | **HPND / MIT-CMU** | pip 安装，不随仓库分发 |
| NumPy 2.5.5 | 字幕渐变/粒子/数值 | **BSD-3-Clause** | pip 安装，不随仓库分发 |
| faster-whisper（small，CPU int8） | 02 质检 + 字幕字级时间戳 | faster-whisper **MIT**；Whisper small 模型 **MIT**；CTranslate2 **MIT**；PyAV **BSD-3-Clause**（内置 FFmpeg 库按 FFmpeg 许可） | 仅做时间戳/质检，不进入成片音轨 |
| Python 3.13.14 | 运行全部脚本 | **PSF-2.0** | 不随仓库分发 |
| PowerShell 7.6.4 / Git 2.56.1 | runner / 版本管理 | PowerShell **MIT**；Git **GPL-2.0** | 仅工具调用，不影响成片 |
| ComfyUI-LTXVideo / ComfyUI-GGUF / ComfyUI-Manager | 已安装但本流程未使用 | 各自上游许可 | 运行 01/04/05 不需要 |
| **楷体 `simkai.ttf`（中易楷体 / KaiTi）** | 歌词、片头片尾主标题 | Windows 系统自带字体，Microsoft/中易版权，**不可再分发** | ❌ 未打包；默认读取 `%WINDIR%\Fonts\simkai.ttf`；商业版建议换 OFL 字体重渲染 |
| **微软雅黑 `msyh.ttc` / `msyhbd.ttc`** | 顶部小标、署名、AI 标识、总览图标题 | Windows 系统自带字体，Microsoft 版权，**不可再分发** | ❌ 未打包；商业版建议换 OFL 字体重渲染 |
| **Noto Serif/Sans CJK（思源宋体/黑体）、霞鹜文楷** | 推荐商用替代（通过 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` 指定） | **SIL OFL 1.1** | 🟢 可商用/嵌入/分发；不得单独出售字体；修改版守 OFL/RFN |
| Linux/macOS 回退字体（ukai、文泉驿、PingFang、宋体等） | `config.py` 路径候选 | 各自许可（Arphic Public License / GPLv2+嵌入例外 / Apple 专有） | 仅路径候选，仓库不含字体文件；macOS 商用同样建议换 Noto/霞鹜文楷 |

> 仓库 `assets/` 的图片包含用上述系统字体渲染出的字幕像素，这是“生成内容（CC BY-NC 4.0）”，不是字体文件分发；请勿把 Windows 字体文件上传到仓库或 Release。逐项工具许可说明见 [docs/13 §3.5–3.6](docs/13-license-inventory.md)。

---

## 5. 内容来源与 AI 生成标识

- **歌词**：《山风跑过的地方》及同专辑另 4 首均为本项目原创（见 `data/song01.json`、`records/music/song_records.json`、`records/original_notes/说明_山野民谣五首.md`）；
- **旋律/人声**：YuE2-3B 本地生成，非采样、非翻唱；
- **画面**：Qwen-Image 2.1 Base + LTX-2.5 本地生成，纯风景、无真实人物肖像、无真实地标特写、无图库素材；
- **字幕/图标/下划线/粒子**：`reproduce/overlay_engine.py` 用 Pillow 几何绘制，无第三方图标库或 emoji；
- **AI 生成标识**：成片已含以下标识（见 `reproduce/overlay_engine.py` 与 `records/original_notes/制作说明_山风跑过的地方_MV.md`）：
  - 片头署名：`词曲 · 本地 YuE2-3B    ｜    画面 · 本地 Qwen-Image 2.1 / LTX-2.5    ｜    全流程本地模型生成`
  - 片尾：`山野民谣 · 全流程本地模型生成 · AI 生成内容`
  - 音频标签：artist=`AI 生成 · YuE2-3B`，album=`山野民谣 · 五首`
- **发布提示**：如《人工智能生成合成内容标识办法》或你发布的平台要求，请保留上述标识并在投稿页勾选“AI 生成内容”；换模型后的商业版请同步改写标识里的模型名。

---

## 6. 想商用怎么办：先看主体，再选三条路

**本仓库现有版本不授予商业使用许可；成片（含 720p 预览、关键帧、母带、同专辑 MP3、QA 图）不能直接商用。** 先回答三个问题，再选路线：

1. **主体是谁？** 个人创作者（以个人身份） / 公司、团队或其他商业实体？——决定 YuE2 是走 Individual Creator Permission 还是商业许可。
2. **年营收多少？**（你 + 关联方，过去 12 个月）——决定 LTX（< 1000 万美元）、MiniMax Music 3（< 2000 万美元）、ACE Music V1 Flash（< 50 万美元）、Stable Audio 3（< 100 万美元）、FLUX.3 Klein（< 500 万美元）、Krea 2（< 100 万美元）等是否仍在免费商用门槛内。
3. **在哪发布？** 公开网页/全球平台还是仅中国大陆？——决定是否能使用 MiniMax H3/H3 Image、HunyuanVideo 1.5 等有地域排除的模型。

### 路线一：换模型重做（推荐，最省心）

保留你拥有权利的原创歌词（可商用/另行授权）与 MIT 自研代码，按下一支内容重新选型并重跑 01→09。按 2026-12-27 复核，推荐的两档如下（详细条件、原文链接见 [docs/13 §4](docs/13-license-inventory.md)）：

| 环节 | 🟢 完全免费商用（零门槛，首选） | 🟡 有条件免费商用（质量备选） | 本片原用（在本片中的处置） |
|---|---|---|---|
| **🎵 音乐（带人声）** | **ACE-Step 1.5 XL Turbo**（MIT；Qwen3 组件 Apache-2.0） | YuE2（个人创作者输出可商用，公司需授权）；MiniMax Music 3（营收 < $2000 万 + 界面显示 “MiniMax-Music3” + AI 标识）；ACE Music V1 Flash（<$50 万 + “ACE Music”链接、不得做音乐生成服务）；Stable Audio 3 Medium（<$100 万 + 注册 + attribution + T5Gemma Gemma Terms） | 个人创作者：可保留 YuE2 音乐（个人许可下）；公司：换 ACE-Step 或取得 YuE2 商业许可 |
| **🖼 关键帧** | **MOSS Image-SFT**（Apache-2.0，A+，你最喜欢的效果）；**SenseNova U1.6**（Apache-2.0，3.1 s，A+）；**Z-Image Turbo**（Apache-2.0，4.6 s）；或 **Qwen-Image-2512 / Qwen-Image-Edit-2511**（Apache-2.0，未测） | FLUX.3 Klein（<$500 万 + 输出复核/AI 披露）；Krea 2 Turbo（<$100 万 + 命名/过滤）；MiniMax H3 Image（地域排除 + <$100 万 + 界面标注）；Ideogram 4.6 Dev（<$100 万，客户营收计入） | 必须换掉 Qwen-Image 2.1 生成的 24 张关键帧（Qwen Research License 仅非商用），或取得 Qwen 商业许可 |
| **🎬 视频** | **Wan2.2 I2V 14B**（Apache-2.0，零门槛；代价：480p/16fps/无原生音频、脸偏软、较慢；需补测/升规格） | LTX-2.5（<$1000 万 + 守 Attachment A）；MiniMax H3（排除 EU/UK/US/KR + <$2000 万 + “MiniMax H3”）；HunyuanVideo 1.5（排除 EU/UK/KR + 1 亿 MAU，未测） | 若你是个人/小主体且年营收 < $1000 万：按 LTX 条件可用；否则换 Wan2.2 或买 LTX 授权 |
| **✍️ 字幕字体** | **Noto Serif/Sans CJK、霞鹜文楷**（SIL OFL 1.1；设 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT`） | — | 换成 OFL 字体重渲染；不要分发 Windows 字体文件 |
| **🧰 剪辑/字幕/编码** | 自研 `overlay_engine.py` 等代码（MIT 可商用）+ ComfyUI/PyTorch/ffmpeg/Pillow/NumPy 本地调用 | — | 可继续使用；不分发 ffmpeg 二进制/修改版 ComfyUI 即无额外义务 |

> **零门槛组合示例**：ACE-Step 1.5 XL Turbo + MOSS Image-SFT（或 SenseNova U1.6 / Z-Image Turbo）+ Wan2.2 I2V 14B + Noto CJK/霞鹜文楷 + MIT 脚本 = **全链路无营收/地域/界面门槛的“完全免费商用”组合**。注意：ACE-Step 只做过短片段对比、Wan2.2 规格较低且本片未用，下一支内容要先补完整时长/1080p 实测。
> **个人创作者高质量组合（有条件）**：YuE2（个人许可）+ MOSS Image-SFT（Apache-2.0）+ LTX-2.5（< $1000 万 + 条件）+ OFL 字体；需重出关键帧、换字体、重新合成，且**不要把旧 NC 素材混入**。
> **不要**把本仓库现有 `assets/` 中的歌曲、母带、成片、预览、关键帧、QA 图用于商业成片——它们均为 CC BY-NC 4.0，即使只截取几秒或换封面也不改变非商用性质；旧歌词是你自己的原创文字，可单独带入新项目。

### 路线二：对现有成片逐项取得授权（想原样保留现有成片时）

- **音乐**：YuE2——个人创作者已可依 Individual Creator Permission 变现输出（不需再申请，但需守条件）；公司/商业实体需向 YuE2 权利方取得商业授权；
- **关键帧**：向 Qwen 申请 Qwen-Image 2.1 商业许可（`model-business@notice.qwencloud.com`），覆盖主模型、VAE 与打包编码器；并确认 Qwen3-VL 打包件许可；
- **视频**：LTX-2.5——年营收（含关联方）< 1000 万美元且遵守 Attachment A 即符合免费商用；≥ 1000 万美元或无法满足条件则购买商业授权；Gemma 4 基座为 Apache-2.0（保留声明），LTX 打包投影部分按 LTX 条款；
- **字体**：确认你的 Windows 字体许可覆盖该商业发行场景，或换 OFL 字体重渲染（推荐）；字体文件本身不得再分发；
- 全部取得后，由你作为内容创作者另行发布商业版本；**但本仓库里已发布的 CC BY-NC 4.0 版本仍然是非商用版本**，不能通过删除/替换本仓库的 `LICENSE-CONTENT.md` 就把已对外发布的版本变成商用许可。第三方用户只能按仓库的 CC BY-NC 4.0 使用。

### 路线三：只想非营利分享

保持现状即可：CC BY-NC 4.0 + 署名 + 标明修改（如适用），遵守 [docs/09](docs/09-licenses-and-compliance.md) 与 §0.2 的边界。非营利影展、个人作品集、技术分享都不需要额外许可。

> 更细的逐项许可、每个模型的原文链接、营收/地域/界面标注条件、换模型要改哪些脚本，见 [`docs/13-license-inventory.md`](docs/13-license-inventory.md)；机器可读清单见 [`data/license_inventory.json`](data/license_inventory.json)。

---

## 7. 免责声明

本文件基于 2026-12-16/17 的项目记录与 2026-12-27 的官方页面/模型卡复核整理，**不构成法律意见**，也不保证第三方许可在其后的版本仍相同。模型、工具与字体的许可条款以各自官方页面与 LICENSE 原文为准；商用、公开分发或大规模使用前，请自行逐项核对并咨询专业人士。若本文件与 CC BY-NC 4.0 法律全文有任何不一致，以法律全文为准。

如有许可问题或希望更正署名/链接，请在仓库开 issue 联系维护者。