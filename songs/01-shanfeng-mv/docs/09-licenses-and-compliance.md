# 09 · 许可、合规与 AI 生成标识

> 先把结论说在最前面：**本仓库这一版是“全本地模型 + 非商用”组合，现有成片不能直接商用。** 代码与脚本按 **MIT** 发布；歌曲/关键帧/镜头/成片/预览/文档等全部内容对外按 **CC BY-NC 4.0** 发布。不能商用的原因不是单独一个 YuE2：**① 本仓库内容许可为 CC BY-NC 4.0；② 关键帧来自 Qwen-Image 2.1（Qwen Research License，仅研究/评估等非商业用途）；③ 字体为 Windows 系统字体；④ LTX-2.5 为有条件免费商用、YuE2 对个人创作者与公司主体规则不同。**
> **本页是工程团队的许可记录整理，不是法律意见**；条款以各模型/工具官方仓库与 LICENSE 原文为准。**2026-12-27 已复核**；逐项明细、原文链接、营收/地域条件与“下一支内容的完全免费商用选型”见 [`docs/13-license-inventory.md`](13-license-inventory.md) 与 [`data/license_inventory.json`](../data/license_inventory.json)。

---

## 0. 一页速查：每一部分是什么版权/许可，成片能怎么用？

### 0.1 各组成部分

| 组成部分 | 权利/归属 | 本仓库许可 | 能商用吗？ |
|---|---|---|---|
| 复现脚本与代码（`reproduce/`） | 本项目作者原创 | **MIT** | ✅ 可以，保留版权与许可声明 |
| 原创歌词、提示词、文档、图表、记录 | 创作者原创（著作权归创作者） | **CC BY-NC 4.0**（仓库对外版本） | ⚠️ 仓库版本仅非商用；创作者本人可对自己原创的歌词/文字另行授权 |
| AI 生成内容：歌曲/人声/母带、关键帧、LTX 镜头、字幕字形像素、成片/预览/GIF/QA 图 | 生成模型输出 + 本项目筛选/剪辑/合成；受上游条款约束 | **CC BY-NC 4.0** | 🚫 本仓库版本不可商用（上游条款另算：见 §2.1） |
| 9 个模型权重 | YuE2 / Qwen / LTX / Gemma 等发布方 | 各自许可（§2.1）；不随仓库分发 | YuE2：CC BY-NC 4.0 + 个人创作者许可（个人输出可变现，公司需授权）；Qwen-Image 2.1：Qwen Research License（🔴 非商用）；Qwen3-VL 8B 上游 Apache-2.0；LTX-2.5：社区许可（<1000 万美元有条件免费商用）；Gemma 4：Apache-2.0（LTX 打包投影部分按 LTX 条件） |
| Windows 字体 `simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` | Microsoft / 中易 | 不随仓库分发 | 成片中只是字形像素；商业版建议换 OFL 字体（Noto CJK / 霞鹜文楷）；不得上传字体文件 |
| 工具（ComfyUI/PyTorch/ffmpeg/Pillow/NumPy/faster-whisper/imageio-ffmpeg） | 各自开源项目 | 各自许可（§2.2）；不随仓库分发 | 正常调用不约束输出；再分发 ffmpeg 二进制（GPLv3 构建）或修改版 ComfyUI（GPL-3.0）需履行相应许可 |
| 外部图库/音乐/真人肖像/图标库 | **未使用** | — | ✅ 无第三方素材，纯风景、原创歌词、自绘图标 |
| **最终成片（1080p 与 720p 预览）** | 上述各项的混合成果 | **CC BY-NC 4.0** | ❌ **本仓库版本不能直接商用**；免费仅限非商业使用（署名 + 标明修改） |

### 0.2 最终成片的使用边界

- **✅ 免费可做（非商业）**：个人观看/学习/收藏；非营利转发与分享；非营利放映、公益影展、技术分享、无广告/无付费的个人作品集；注明署名与链接后转载、截图、剪辑片段用于非营利介绍；非营利二创（注明修改、不得商用）。
- **❌ 未获授权不可做**：广告、品牌宣传、带货、电商素材、付费课程/会员、付费下载、客户交付、商业展览/演出、以成片或音频售卖商品/服务、**平台广告分成或创作激励**、品牌合作、商业获客性质的展示；单独出售/授权母带、歌曲、关键帧、镜头；抹去署名或 AI 生成标识后重新发布。
- **⚠️ 可商用的是“代码”，不是“成片”**：MIT 只覆盖 `reproduce/` 里的脚本逻辑；本片音频/画面/成片/预览/关键帧全部是 CC BY-NC 4.0，不能因为代码是 MIT 就把成片当商用素材。
- **✅ 署名要求**：转载/分享/二创请注明 `local-ai-lyrics-song-music-mv-pipeline`、《山风跑过的地方》、许可 CC BY-NC 4.0 与仓库链接，并标明是否修改；CC BY-NC 4.0 不含 ShareAlike，不强制改编采用同一许可，但不得用于商业目的，也不得附加额外限制。

### 0.3 版权归属的三个要点

1. **版权归权利人，仓库只是“许可”**：本项目未转让原创歌词、文档、代码的著作权；你作为创作者可另行商用/授权自己原创的歌词与文字，但不能把受上游条款约束的 AI 音频/画面单独授出商业权。
2. **AI 生成物的版权保护因法域而异**：纯 AI 输出在不少法域难以获得独占著作权，在中国需有人的实质性智力投入才可能受保护。因此仓库按“上游许可 + CC BY-NC 4.0”保守发布，不宣称对 AI 原始输出拥有完整、可自由再许可的版权。
3. **泛化署名**：仓库统一使用 `local-ai-lyrics-song-music-mv-pipeline contributors`，不含个人真名；如需实名可改 `LICENSE-CONTENT.md` 署名示例、`CITATION.cff` 与 README。

### 0.4 2026-12-27 复核更正（很重要）

| 项目 | 旧记录 / 容易误解的说法 | 复核后的准确说法 |
|---|---|---|
| YuE2-3B | “CC BY-NC 4.0 仅非商用，一票否决” | 权重仍为 CC BY-NC 4.0，但 2026-09-16 的 `MODEL_LICENSE` 增加 **Individual Creator Permission**：个人创作者可以发布/出售/授权/变现输出（含交付客户），无需另付费；公司/商业实体使用权重仍需商业许可。 |
| Gemma 4 | “Gemma Terms of Use” | **Gemma 4 全系 Apache-2.0**；LTX 打包的 `with-proj-ltx-2.5` 投影部分按 LTX 许可处理。 |
| Qwen3-VL 8B | “随 Qwen 系列许可” | 上游 `Qwen3-VL-8B-Instruct` 是 **Apache-2.0**；但 Qwen-Image 2.1 主模型/VAE 是 **Qwen Research License**，不能用 Qwen3-VL 的 Apache 来“洗白” Qwen-Image 2.1 关键帧。 |
| LTX-2.5 | “社区许可，以最新为准” | **LTX-2.x Community License**：年营收（含关联方）< 1000 万美元可免费商用（含输出），须守 Attachment A（公开传播机器生成披露、不得直接做竞品、不得训练竞品/其他模型、不得绕过安全/水印等）；≥ 1000 万美元需付费商业协议；Lightricks 不主张用户输出所有权。 |
| 下一步选型 | “其余模型许可未核对” | 已复核：**ACE-Step 1.5 XL Turbo（MIT）、MOSS Image / SenseNova U1.6 / Z-Image Turbo（Apache-2.0）、Wan2.2 I2V 14B（Apache-2.0）** 是“完全免费商用（零门槛）”候选；详见 [docs/13 §4](13-license-inventory.md)。 |

**一句话**：**现有成片不能直接商用**；商业使用要么**换掉 Qwen-Image 2.1 关键帧与 Windows 字体**（个人创作者可在个人许可下保留 YuE2 音乐；公司还需换音乐或取得 YuE2 授权；LTX 按年营收 < 1000 万美元条件或替换为 Wan2.2），要么逐项取得授权。完整逐项表与三条商用路线见 [`LICENSE-CONTENT.md`](../LICENSE-CONTENT.md) §0/§6，以及 [`docs/13-license-inventory.md`](13-license-inventory.md)。

---

## 1. 本仓库自身怎么许可（双许可）

| 范围 | 许可 | 文件 | 你被允许做什么 |
|---|---|---|---|
| **代码**：`reproduce/*.py`、`run_all.ps1/.sh`、`config.example.json`、`requirements.txt`、`.github`（如有） | **MIT** | [`LICENSE`](../LICENSE) | 使用、复制、修改、合并、发布、分发、再许可、销售——保留版权与许可声明即可 |
| **内容**：`docs/`、`data/`、`records/`、`assets/`（图片、音频、GIF、预览视频）、`README*.md`、`PUBLISHING.md`、`CITATION.cff` | **CC BY-NC 4.0** | [`LICENSE-CONTENT.md`](../LICENSE-CONTENT.md) | 署名 + 标明修改 + 非商业目的使用；禁止用于商业获利；不得附加额外限制。**CC BY-NC 4.0 不含 ShareAlike，不强制改编沿用同许可**（若沿用同一许可只是最稳妥推荐，见原文） |
| 第三方模型权重、ComfyUI、ffmpeg、字体 | **不包含在本仓库**，各自许可 | 见 §2 | 本仓库不重新分发任何模型权重、可执行程序或 Windows 字体 |

**为什么内容用 NC 而不是 CC BY 或 CC0**：
1. 本片含 Qwen-Image 2.1 关键帧（Qwen Research License，仅非商用）与 Windows 字体渲染，整包按 CC BY-NC 4.0 发布最保守、最不容易误导复用；
2. LTX-2.5 是有条件社区许可，且 YuE2 对公司主体需要商业许可；统一 NC 可避免下游误以为个人能用就等于公司能用；
3. 如果下一支内容全链路使用“完全免费商用”模型、且歌词也是自己原创，可以另起新仓库采用 MIT/CC BY 4.0 或其他商业友好许可——但不要从本仓库复制 NC 资产。

> 如果只想复用**代码/脚本/提示词结构**而不使用任何生成音频/图片：代码部分 MIT 可自由使用；`data/shotlist.json` 里的提示词文本与统计数字属于内容（CC BY-NC 4.0），你可在注明来源、非商业的前提下使用；商用请自行重写/重测。

---

## 2. 第三方模型、工具与字体许可清单（2026-12-27 复核）

完整逐项说明（营收/地域/界面标注/注册等条件、原文链接、选型池全部 11+ 个图像模型和 4+ 个视频/音乐模型）见 **[docs/13-license-inventory.md](13-license-inventory.md)**。这里保留与本片直接相关的摘要。

### 2.1 生成模型（9 个权重文件）

| 模型（文件） | 在本片中的角色 | 是否随仓库分发 | 许可 / 关键条件（2026-12-27） | 对本项目的约束 |
|---|---|---|---|---|
| **YuE2-3B INT8**（`yue2_3b_int8_convrot.safetensors`） | 歌曲 + 人声 + ABC 谱（3 候选） | 否（仅音频产物随仓库） | **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**；代码 Apache-2.0 | 🟡 **个人创作者**可发布/出售/授权/变现输出（含客户交付），无版税；**公司/商业实体**需另行取得商业许可；不得再分发权重；本仓库版本按 CC BY-NC 4.0 发布 |
| **Qwen-Image 2.1 Base INT8**（`qwen_image_2.1_int8_convrot.safetensors`） | 24 张关键帧 | 否（JPG 副本随仓库） | **Qwen Research License Agreement**（仅 research/evaluation 等非商业用途；商用联系 `model-business@notice.qwencloud.com`） | 🔴 仅按非商用发布；商用须取得 Qwen 商业许可或换 Apache-2.0 图像模型重出 |
| **Qwen3-VL 8B INT8**（`qwen3vl_8b_int8_convrot.safetensors`） | Qwen-Image 2.1 文本编码器 | 否 | 上游 `Qwen3-VL-8B-Instruct` 为 **Apache-2.0**；Comfy-Org 打包仓若另有 LICENSE 以其为准 | 🟢 上游权重可商用；但只是 Qwen-Image 2.1 的条件编码器，不解除主模型限制 |
| **Qwen-Image 2.1 VAE BF16**（`qwen_image_2.1_vae_bf16.safetensors`） | Qwen VAE | 否 | **Qwen Research License**（随 Qwen-Image 2.1 发布） | 🔴 同主模型 |
| **LTX-2.5 22B distilled NVFP4**（`ltx-2.5-22b-distilled-transformer-nvfp4.safetensors`） | 24 段图生视频 | 否（仅预览/抽帧随仓库） | **LTX-2.x Community License**；代码 Apache-2.0 | 🟡 年营收（含关联方）< 1000 万美元可免费商用（含输出），须守 Attachment A（机器生成披露、不得直接做竞品、不得训练竞品/其他模型、不得绕过安全/水印等）；≥ 1000 万美元需付费协议；本仓库按 CC BY-NC 4.0 更保守发布 |
| **Gemma 4 12B**（`gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`） | LTX-2.5 文本编码器 | 否 | **Gemma 4 基座 Apache-2.0**；LTX 专用 proj/打包部分按 **LTX-2.x Community License** | 🟢 Gemma 4 本身商用友好；打包文件按 LTX 条件处理更稳 |
| **LTX-2.5 Video VAE BF16**（`ltx-2.5-video-vae-bf16.safetensors`） | 视频 VAE 解码 | 否 | **LTX-2.x Community License** | 同 LTX 条件 |
| **LTX-2.5 Audio VAE BF16**（`ltx-2.5-audio-vae-bf16.safetensors`） | 音频分支（生成的环境声成片未用） | 否 | **LTX-2.x Community License** | 已加载但未进成片，不产生额外输出权利 |
| **LTX-2.5 Latent Spatial Upscaler ×2**（`ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`） | 潜空间 ×2 放大 | 否 | **LTX-2.x Community License** | 同 LTX 条件 |

完整文件名、字节数、SHA-256、ComfyUI 子目录见 `data/model_manifest.json` 与 [08 §3](08-reproduce-step-by-step.md#3-9-个模型权重放哪里叫什么怎么校验)。

### 2.2 软件与工具

| 工具 | 在流程中的位置 | 是否随仓库分发 | 许可（2026-12-27 复核） | 备注 |
|---|---|---|---|---|
| **ComfyUI 0.49.1** | 01/04/05 的推理运行时 | 否（仅通过 HTTP API 调用） | **GPL-3.0** | HTTP 调用独立进程不使脚本/工作流/成片成为 GPL 衍生；修改并分发 ComfyUI 本身须守 GPL-3.0；本仓库不含其代码 |
| **PyTorch 2.15.0+cu132** | ComfyUI 后端 | 否 | **BSD-3-Clause** | — |
| **NVIDIA CUDA/cuDNN/cuBLAS** | PyTorch cu132 wheel 内置 | 否 | NVIDIA 专有 EULA | 输出不受约束；不得单独再分发 |
| **ffmpeg 9.0.2**（imageio-ffmpeg 自带 gyan.dev essentials 构建） | 02/03/06/07/08 的转码、测量、拼接、编码 | 否（仅命令行调用） | **GPLv3**（本机 `configuration` 含 `--enable-gpl --enable-version3`；上游主体为 LGPL-2.1+） | 仅调用外部可执行文件，输出（MP4/FLAC）不受 GPL 传染；仓库不分发二进制；对外分发 ffmpeg 需自行守 GPLv3 |
| **imageio-ffmpeg 0.8.2** | 定位/调用 ffmpeg | 否（pip 安装） | **BSD-2-Clause**（包装库；wheel 内 ffmpeg 二进制另按其许可） | — |
| **Pillow 13.0.0** | 字幕引擎、拼图 | 否（pip 安装） | **HPND / MIT-CMU** | 宽松、可商用 |
| **NumPy 2.5.5** | 字幕渐变/粒子、数值 | 否（pip 安装） | **BSD-3-Clause** | — |
| **faster-whisper（small，CPU int8）** | 02 质检 + 字幕字级时间戳 | 否（pip 安装 + 首次下载模型） | faster-whisper **MIT**；Whisper small 模型 **MIT**；CTranslate2 **MIT**；PyAV **BSD-3-Clause**（内置 FFmpeg 库按 FFmpeg 许可） | 仅做时间戳/质检，不进入成片音轨 |
| **Python 3.13.14 / PowerShell 7.6.4 / Git 2.56.1** | 运行脚本 / runner / 版本管理 | 否 | PSF-2.0 / MIT / GPL-2.0 | 工具本身不影响成片许可 |
| **ComfyUI-LTXVideo / ComfyUI-GGUF / ComfyUI-Manager** | 已安装但**本流程未使用** | 否 | 各自上游许可 | 运行 01/04/05 不需要它们 |

### 2.3 字体（不随仓库分发）

| 字体 | 用途 | 许可与再分发 | 仓库里的处理 |
|---|---|---|---|
| **楷体 `simkai.ttf`（中易楷体 / KaiTi）** | 歌词、片头片尾主标题 | Windows 系统自带字体，**Microsoft/中易版权，不可随仓库再分发** | ❌ 未打包字体文件；默认读取 `%WINDIR%\Fonts\simkai.ttf`（你需拥有合法 Windows 字体许可）；商业版建议换 OFL 字体重渲染 |
| **微软雅黑 `msyh.ttc` / `msyhbd.ttc`** | 顶部小标、署名、片尾 AI 标识、总览图标题 | Windows 系统自带字体，**Microsoft 版权，不可再分发** | ❌ 未打包；默认读取 `%WINDIR%\Fonts\msyh.ttc` / `msyhbd.ttc`；商业版建议换 OFL |
| **Noto Serif CJK / Noto Sans CJK（思源宋体/黑体）** | 推荐商用替代（`SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT`） | **SIL OFL 1.1** | 🟢 可商用/嵌入/分发；不得单独出售字体；修改版守 OFL/RFN |
| **霞鹜文楷 LXGW WenKai** | 推荐楷体替代 | **SIL OFL 1.1** | 🟢 可商用；自行下载后通过环境变量指定 |
| Linux/macOS 回退字体（`ukai.ttc`、文泉驿正黑、PingFang、宋体等） | 同上 | 各自许可（Arphic Public License / GPLv2+嵌入例外 / Apple 专有） | 只是 `config.py` 的路径候选；仓库不含字体文件；macOS 商用同样换 Noto/霞鹜文楷 |

> **要紧的事**：仓库里的 `assets/` 图片包含由 simkai/msyh 渲染出的字幕像素，这是“生成内容（CC BY-NC 4.0）”而非字体文件分发；请不要把 Windows 字体文件上传到仓库/Release。Linux/macOS 用户按 [08 §7](08-reproduce-step-by-step.md#7-linux--macos-复现注意) 换开源字体后，字形会与原始成片不同（SHA-256 不同，但流程可用）。

---

## 3. 内容来源与原创性声明

| 内容 | 来源 | 第三方权利风险 |
|---|---|---|
| 歌词 18 句（《山风跑过的地方》）及同专辑另 4 首歌词 | 项目**原创**（`data/song01.json`、`records/music/song_records.json`） | 无第三方歌词；未见引用他人作品 |
| 旋律 / 编曲 / 人声 | YuE2-3B 本地生成（非采样、非翻唱） | 无第三方采样；输出受 YuE2 个人创作者许可/公司商业许可与仓库 NC 双重约束；商用前建议做旋律相似度人工复核 |
| 24 张风景关键帧 / 24 段镜头 | Qwen-Image 2.1 Base + LTX-2.5 本地生成，**纯风景、无真实人物、无真实地标特写** | 无图库素材、无肖像；关键帧 Qwen Research License 非商用；视频 LTX 有条件；AI 生成物在部分法域版权认定不同 |
| 字幕 / 图标 / 下划线 / 粒子 | 自研 `reproduce/overlay_engine.py`，全部用 Pillow 几何绘制（无第三方图标库/字体图标/emoji） | 无第三方图标素材；字体为系统字体渲染像素，商业版建议换 OFL |
| 流程图（`assets/diagrams/*.svg`） | 本项目自绘 SVG | 原创；仓库内容 CC BY-NC 4.0 |
| 选型评测里的测试图（如 11 个图像模型横评图） | 只保留文字记录（`records/selection/*.md`）与统计，**测试图本身未打包** | 避免分发可能受各模型许可约束的图片 |

---

## 4. 想商用？逐项替换 / 授权路线（摘要）

**先判断三件事**：① 主体是个人创作者还是公司/商业实体；② 你与关联方过去 12 个月总营收；③ 发布地区（有些模型排除 EU/UK/US/KR 等）。详细条件见 [docs/13 §4](13-license-inventory.md)。

| 环节 | 本片原用（现状） | 🟢 完全免费商用（零门槛）替代 | 🟡 有条件免费商用替代 | 要注意什么 |
|---|---|---|---|---|
| 🎵 歌曲/人声 | YuE2-3B（个人输出可商用；公司需授权） | **ACE-Step 1.5 XL Turbo（MIT）**；Qwen3-1.7B / Qwen3-Embedding-0.6B 组件 Apache-2.0 | 个人创作者可留 YuE2；MiniMax Music 3（年营收 < 2000 万美元 + 界面显示 “MiniMax-Music3” + AI 标识）；ACE Music V1 Flash（< 50 万美元 + “ACE Music”链接，不得做音乐生成服务）；Stable Audio 3 Medium（< 100 万美元 + 注册 + attribution + T5Gemma Gemma Terms） | 这 4 个可商用替换只做过 30 s 器乐或约 60 s 人声对比，**未做 1.5–2 分钟完整歌 + 3 seed 抽卡**；换模型后要重跑 ASR 质检、母带与完整时长测试并留存许可证据 |
| 🖼 关键帧 | Qwen-Image 2.1 Base（Qwen Research License，🔴 非商用） | **MOSS Image-SFT（Apache-2.0，A+，18.2 s，你最喜欢的效果）**；**SenseNova U1.6（Apache-2.0，3.1 s，A+）**；**Z-Image Turbo（Apache-2.0，4.6 s）**；或 Qwen-Image-2512 / Qwen-Image-Edit-2511（Apache-2.0，未测） | FLUX.3 Klein（< 500 万美元 + 输出复核/AI 披露）；Krea 2 Turbo（< 100 万美元 + 命名/过滤）；MiniMax H3 Image（地域排除 + < 100 万美元 + 界面标注）；Ideogram 4.6 Dev（< 100 万美元，客户营收计入） | 必须重出 24 张并重新跑 04→09；不要混入旧关键帧；每个模型核对官方 LICENSE 并截图存档 |
| 🎬 视频 | LTX-2.5 22B（🟡 年营收 < 1000 万美元可免费商用，须守 Attachment A） | **Wan2.2 I2V 14B（Apache-2.0）**，但 832×480@16fps、无原生音频、脸偏软，需补测/升规格 | LTX-2.5（年营收 < 1000 万美元 + 条件；本片采用）；MiniMax H3 / FastH3（排除 EU/UK/US/KR + 年营收 < 2000 万美元 + “MiniMax H3”标注）；HunyuanVideo 1.5（排除 EU/UK/KR + 1 亿 MAU，未测） | 做全球发布/面向美欧英韩受众不要用 MiniMax H3；LTX 超营收门槛须购买商业授权；不建议在商业项目中使用未核实许可的第三方 LoRA |
| ✍️ 字幕引擎与字体 | 自研 MIT + Windows 字体 | 自研 `overlay_engine.py`（MIT）+ **Noto Serif/Sans CJK 或霞鹜文楷（OFL 1.1）** | — | 通过 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` 指向 OFL 字体；换字后重跑 06→09，成片 SHA 会变；字体文件不要入库 |
| 🎼 最终成片 | 含 Qwen-Image 2.1 关键帧 + Windows 字体 + 仓库 NC 许可 | 换用上表零门槛组合后重新跑 01→09；旧 NC 资产一律不混用 | 个人创作者高质量组合：YuE2（个人许可）+ MOSS/SenseNova（Apache-2.0）+ LTX（< 1000 万美元 + 条件）+ OFL 字体 | 不要直接商用本仓库现有 `assets/` 里的音频/成片/关键帧/预览/母带 |

> 三条路径：① **换模型重做**（推荐，最省心；个人可保留 YuE2 音乐，公司换 ACE-Step 或取得 YuE2 授权；关键帧与字体必须换）；② **对现有成片逐项取得授权**（YuE2 公司许可 / Qwen 商业许可 / LTX 超门槛或条件 / 字体确认或重渲染）；③ **非营利分享**保持现状即可。无论哪条，本仓库已发布的 CC BY-NC 4.0 版本仍然是非商用版本。

---

## 5. AI 生成内容标识（已在成片内 + 仓库内落实）

| 位置 | 标识内容 | 说明 |
|---|---|---|
| 片头底部署名（0.70–8.55 s，透明度 0.92） | `词曲 · 本地 YuE2-3B    ｜    画面 · 本地 Qwen-Image 2.1 / LTX-2.5    ｜    全流程本地模型生成` | 明确写出两个生成模型与“全流程本地模型生成” |
| 片尾 AI 标识（109.82–111.46 s） | `山野民谣 · 全流程本地模型生成 · AI 生成内容` | “AI 生成内容”字样，配合 40% 深色柔幕确保可读 |
| 母带/MP3 元数据 | `artist=AI 生成 · YuE2-3B`；`album=山野民谣 · 五首` | 播放器/文件属性可见 |
| 仓库 README / 文档 | 明确声明全流程 AI 生成、无真人肖像、纯风景、非商用 | 见 README 顶部与“许可与致谢” |
| 发布到其它平台时 | 建议勾选平台的“AI 生成”标签/声明，尤其 YouTube、B 站、抖音、小红书等对 AIGC 有标识要求的平台 | 各平台规则不同，发布者自行确认；换模型后的商业版要同步改写片头片尾的模型名 |

> 说明：成片里的 AI 标识主要是“来源透明”，不构成对任何国家/地区法规的合规认证；若用于公开传播，请按发布地法律法规与平台规则补充标识（如显式水印、简介声明等）。

---

## 6. 发布前风险清单（自查）

- [ ] 上传 GitHub 时**不包含**任何 `.safetensors` 权重、ComfyUI/ffmpeg 二进制、Windows 字体文件（仓库已 `.gitignore` 模型/输出/字体，请保持）。
- [ ] `reproduce/config.local.json` 与 `outputs/` 不入库（已在 `.gitignore`）。
- [ ] 如果你从原项目拷了原始 1080p 成片/镜头到公开仓库/Release：**先确认你有权公开分发**，并接受其 CC BY-NC 4.0 定位；不要把包含 Windows 字体的渲染工程文件当作字体再分发。
- [ ] 不把测试用的其他模型评测图片（11 模型人像横评图等）上传——各模型输出许可不同，本仓库只保留文字记录。
- [ ] 商用前：逐项打开 **YuE2 / Qwen-Image 2.1 / Qwen3-VL / LTX-2.5 / Gemma 4** 官方仓库的 LICENSE 原文，确认最新条款、你的主体身份（个人/公司）、年营收（含关联方）与发布地区；并按 [docs/13 §4.5](13-license-inventory.md) 的九步闸门清单执行。
- [ ] 若选“零门槛完全免费商用”路线：用 ACE-Step 1.5 XL Turbo（MIT）+ MOSS Image-SFT / SenseNova U1.6 / Z-Image Turbo（Apache-2.0）+ Wan2.2 I2V 14B（Apache-2.0）+ OFL 字体；旧 NC 音频/关键帧/成片/预览不要混入。
- [ ] 发布到平台时按 §5 做 AI 生成标识。

---

## 7. 参考文件

- 代码许可全文：[`LICENSE`](../LICENSE)（MIT）
- 内容许可与第三方清单：[`LICENSE-CONTENT.md`](../LICENSE-CONTENT.md)（CC BY-NC 4.0 摘要 + 第三方模型/字体/工具列表）
- **逐项许可清单、输出授权链与“完全免费商用”选型指南**：[`docs/13-license-inventory.md`](13-license-inventory.md)
- 机器可读许可登记：[`data/license_inventory.json`](../data/license_inventory.json)
- 选型时的许可对比原文（历史记录，部分许可表述以 docs/13 为准）：`records/selection/*.md`（2026-12-16）
- 模型清单与哈希：[`data/model_manifest.json`](../data/model_manifest.json)
- 原始制作说明（含当时的许可核对）：`records/original_notes/制作说明_山风跑过的地方_MV.md`、`说明_山野民谣五首.md`、`制作说明_云阶雪未归_MV.md`
- 官方许可链接汇总：[`docs/13-license-inventory.md`](13-license-inventory.md) §5