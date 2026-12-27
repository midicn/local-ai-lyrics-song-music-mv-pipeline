# 13 · 逐项许可清单、输出授权链与“完全免费商用”选型指南

> **复核日期**：2026-12-27（本仓库整理时重新查阅官方页面与模型卡；原始日志与 2026-12-16/17 的制作说明保留原样，属于当时口径）
> **适用范围**：本片《山风跑过的地方》真正用到的 9 个权重、全部运行工具与字体；以及 2026-12-16 选型池里出现过的音乐 / 图像 / 视频模型，方便下一支内容直接换用。
> **性质声明**：本页是工程团队的许可记录整理，**不是法律意见**。许可条款可能更新，商业发布或大规模分发前请以官方最新 `LICENSE` 原文为准，必要时咨询专业律师。

---

## 0. 先看结论：本次复核更新的 5 个关键事实

上一版文档（2026-12-17 整理）有几处表述过于保守或不够准确；本页以 **2026-12-27 复核**为准，并保留原始记录不改写：

| # | 项目 | 上一版的写法 | 2026-12-27 复核后的准确写法 | 对“完全免费商用”的影响 |
|---|---|---|---|---|
| 1 | **YuE2-3B** | “CC BY-NC 4.0 仅非商用，YuE2 一票否决” | 权重仍是 **CC BY-NC 4.0**，但官方 `MODEL_LICENSE` 于 **2026-09-16** 增加了 **Individual Creator Permission**：**个人创作者**（以个人身份，非公司）可以发布、分发、出售、授权、变现 YuE2 生成的输出，包括交付给客户，无需另付授权费或版税；**公司/商业实体使用权重**仍需另行取得商业许可。代码是 Apache-2.0。 | 对**个人创作者**：音乐输出可以商用（需守 responsible-use 条件，署名是鼓励而非强制）；对公司：仍需授权。它不再是“对所有人都一票否决”，但也不是无条件开源。 |
| 2 | **Gemma 4** | “Gemma Terms of Use（含使用限制）” | **Gemma 4 全系改为 Apache-2.0**（Google 2026-04-02 发布）。本项目用的是 LTX 打包的 `with-proj-ltx-2.5` 编码器权重，打包/投影部分按 LTX-2.x 社区许可处理；Gemma 4 基座本身是 Apache-2.0。 | 编码器本身不再是商用瓶颈。 |
| 3 | **Qwen3-VL 8B** | “随 Qwen 系列许可（以官方为准）” | 上游 `Qwen/Qwen3-VL-8B-Instruct` 是 **Apache-2.0**；但 **Qwen-Image 2.1 主模型、VAE 与整套发布**是 **Qwen Research License Agreement（qwen-research）**：只允许研究/评估等非商业用途，商用须另向 `model-business@notice.qwencloud.com` 申请商业许可。 | **关键瓶颈**：Qwen-Image 2.1 的 24 张关键帧不能商用；换可商用图像模型或取得 Qwen 商业许可。 |
| 4 | **LTX-2.5** | “LTX 社区许可（年营收 < 1000 万美元可免费商用，以最新为准）” | 确认：权重为 **LTX-2.x Community License**；**年营收 < 1000 万美元**的主体可免费商用（含输出），但须遵守 Attachment A（可接受使用、公开传播需可理解的“机器生成”披露、不得用于竞品训练或直接竞品、不得绕过安全/水印等）；**≥ 1000 万美元**须签付费商业协议。代码 Apache-2.0；Lightricks 不主张对用户输出的所有权。 | 对小主体是“有条件免费商用”，不是 OSI 式无条件；大主体或无法满足条件时换 Wan2.2 或买授权。 |
| 5 | **选型池** | “其余 10 个图像模型许可未逐一核对” | 已复核：**MOSS Image、SenseNova U1.6、Z-Image Turbo** 的权重均为 **Apache-2.0**（完全免费商用）；**Wan2.2 I2V 14B** 为 **Apache-2.0**；**ACE-Step 1.5 XL Turbo** 为 **MIT**（其 Qwen3 组件 Apache-2.0）；**FLUX.3 Klein**（年营收 < 500 万美元）、**Krea 2 Turbo**（< 100 万美元）、**Ideogram 4.6 Dev**（< 100 万美元，非本项目测的旧版 Ideogram 4）、**MiniMax H3 / H3 Image**（地域排除 + 营收门槛）均为有条件免费商用。 | 下一支内容可以组出**全链路零门槛免费商用**的模型组合（见 §4）。 |

### 0.1 那现有成片现在能不能商用？

**不能直接商用。** 不是“YuE2 一票否决”，而是四层原因叠加：

1. **本仓库的内容许可**：本仓库对外把除代码外的全部内容（含成片 / 预览 / 歌曲 / 关键帧 / QA 图 / 文档）统一按 **CC BY-NC 4.0** 发布；第三方拿到本仓库版本只能非商业使用。
2. **Qwen-Image 2.1 关键帧**：Qwen Research License 只允许研究/评估等非商业用途；现有 24 张关键帧是整片画面的根，不替换就不能商业发行。
3. **字幕字体**：`simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` 是 Windows 系统字体，不随仓库分发；成片虽只含渲染后的字形像素，但做商业发行前最稳妥的是换成 OFL 字体（如思源宋体 / 思源黑体 / 霞鹜文楷）并重新渲染。
4. **音乐与视频的条件性**：
   - 音乐 **YuE2**：**个人创作者**可依 Individual Creator Permission 变现输出；**公司主体**需另行取得 YuE2 商业许可，或换成 ACE-Step 1.5 XL Turbo（MIT）。
   - 视频 **LTX-2.5**：年营收 < 1000 万美元且遵守条款时可免费商用；≥ 1000 万美元需付费商业协议。即使 LTX 合规，也不能抵消 Qwen-Image 2.1 与仓库 NC 许可的限制。

> **想做商业版怎么办？** 个人创作者：可保留自己原创歌词 + 自己重新母带的 YuE2 音乐（在个人创作者许可下）+ MIT 脚本，**换掉 24 张关键帧（MOSS / SenseNova U1.6 / Z-Image Turbo 等 Apache-2.0 模型）和字体（OFL）**，视频按 LTX 条件或换 Wan2.2，然后另起一个新版本发布，**不要把本仓库现有 `assets/` 里的关键帧 / 成片 / 预览混进去**。公司主体：音乐也换成 ACE-Step 1.5 XL Turbo 或取得 YuE2 商业许可。详见 §4。

---

## 1. 状态图例：四种商用类型

| 标记 | 类型 | 判定标准 | 典型许可 |
|---|---|---|---|
| 🟢 | **完全免费商用（零门槛）** | 没有营收上限、地区排除、界面/署名强制、注册或另行申请；通常为 OSI 认可宽松许可 | MIT、Apache-2.0、BSD-3-Clause |
| 🟡 | **有条件免费商用** | 满足条件可免费商用；条件通常包括营收上限、地区排除、界面标注、注册、AI 披露、不得做竞品/不得训练其他模型等 | LTX-2.x Community、MiniMax H3 Community、FLUX Kommunity、Krea 2 Community、CC BY-NC + Individual Creator Permission |
| 🔴 | **仅非商用 / 研究评估** | 许可明确只允许非商业或研究/评估；商用须单独取得书面许可 | Qwen Research License、Ideogram 4 Non-Commercial（旧版） |
| ⚪ | **未核对 / 不适用** | 本次未找到官方许可原文，或该工具/资产不进入成片且不影响输出 | 待核模型、已安装但未使用组件 |

**三个容易混淆的边界：**

- **“输出归你” ≠ “可以商用”**：有的模型说用户拥有输出（如 Qwen 公开表态、LTX 帮助中心），但模型许可仍可能限制商业使用场景；两者要分开看。
- **“权重免费下载” ≠ “开源”**：MiniMax H3 / H3 Image、Krea 2、FLUX.3 Klein、LTX-2.5 都是开放权重 + 自定义社区许可，不是 OSI 开源。
- **“工具有 GPL” ≠ “成片要 GPL”**：用 GPL 的 ComfyUI/ffmpeg 生成或处理 MP4，不会让 MP4 变成 GPL 作品；GPL 约束的是**分发工具本身/修改版**的行为。真正决定成片能否商用是模型许可、素材与字体。

---

## 2. 本片逐层“输出授权链”：每一层来自哪里、受什么约束

| 输出层 | 具体文件 / 内容 | 生成 / 加工工具 | 上游许可对“输出”的效果 | 现有成片能否商用？ |
|---|---|---|---|---|
| **① 原创歌词与文字** | 18 句歌词、5 首同专辑歌词、分镜提示词、制作说明、文档、SVG 图 | 创作者原创 + 本项目编写 | 著作权归创作者；本仓库对外按 **CC BY-NC 4.0** 发布 | 仓库版本仅非商用；创作者对自己原创的歌词/文字可另行授权或商用 |
| **② 歌曲 / 人声 / 母带** | `song01_final.flac/.mp3`、3 个 s01 候选试听、同专辑 s02–s05 MP3；成片的 AAC 音轨 | **YuE2-3B INT8** 生成；`02_check_song_asr.py`（faster-whisper）选稿；`03_master_song.py` + ffmpeg 做 −16 LUFS 母带 | 权重 **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**：个人创作者可发布/出售/授权/变现输出（含交付客户），无授权费/版税；公司需商业许可。音频编码/测量工具不改变输出许可 | ❌ 仓库版本按 CC BY-NC 4.0；个人创作者可另行商业利用 YuE2 音乐输出（公司不可） |
| **③ 24 张关键帧** | 24 张 PNG（原项目）/ 24 张 JPG（仓库）；QA 关键帧总览图 | **Qwen-Image 2.1 Base INT8** + **Qwen3-VL 8B INT8** 文本编码器 + **Qwen-Image 2.1 VAE**；Pillow 拼图 | **Qwen Research License**：仅研究/评估等非商业用途；商用须单独向 Qwen 申请商业许可。Qwen3-VL 上游虽 Apache-2.0，但不改变主模型研究许可 | ❌ 不能商用；必须换 Apache-2.0 图像模型重出 24 张，或取得 Qwen 商业许可 |
| **④ 24 段镜头 / 时间线** | 24 段 1920×1088、24 fps 镜头 MP4；`base_timeline.mp4` | **LTX-2.5 22B distilled NVFP4** + **Gemma 4 12B（LTX 打包编码器）** + 视频 VAE + ×2 潜空间放大器（音频 VAE 已加载但输出未采用） | LTX-2.x Community License：年营收 < 1000 万美元可免费商用（含输出），须守 Attachment A（公开传播需机器生成披露、不得做竞品或训练竞品、不得绕过安全措施等）；≥ 1000 万美元需付费商业协议。Gemma 4 基座 Apache-2.0。Lightricks 不主张用户输出所有权 | ⚠️ 有条件可商用（小主体）；仓库版本仍按 CC BY-NC 4.0；大主体需购买授权或换 Wan2.2 / 取得许可 |
| **⑤ 字幕 / 片头片尾 / 图标** | 烧录的子幕、金色手绘线、13 种图标、粒子/风线、片头片尾字卡 | `reproduce/overlay_engine.py`（**MIT**）+ Pillow；字体：Windows `simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` | 代码 MIT；字体是 Microsoft/中易专有字体（不随仓库分发）；成片含的是渲染后的字形像素，不是字体文件；商业发行建议替换 OFL 字体以消除不确定性 | ⚠️ 仓库版本按 CC BY-NC 4.0；商业版建议换 OFL 字体重渲染 |
| **⑥ 编码 / 封装 / 质检** | 1080p 成片 MP4（H.264 + AAC）、720p 预览、`final_verify.json` | Python 3.13 / Pillow / NumPy / **ffmpeg 9.0.2（imageio-ffmpeg 打包的 gyan.dev GPLv3 构建）**；faster-whisper（质检） | 工具自身许可不约束输出（ffmpeg 输出不是 GPL 衍生作品）；仓库不分发任何二进制 | 工具不构成障碍；仓库版本按 CC BY-NC 4.0 |
| **⑦ 衍生展示资产** | 720p 预览、3 个 GIF、封面、24 镜总览、20 帧成片总览、6 帧字幕样式、抽帧条、QA 拼图 | 从 ③④⑤⑥ 剪辑/拼图得到 | 继承上游 + 仓库 **CC BY-NC 4.0** | ❌ 随仓库版本仅非商用 |
| **⑧ 代码 / 文档 / 数据 / 记录** | `reproduce/` 17 个文件；`docs/01`–`docs/13`；`data/`、`records/`、`assets/diagrams/` | 本项目作者 | 代码 **MIT**；文档/数据/记录/图表 **CC BY-NC 4.0**；`reproduce/shots_data.py` 内嵌的歌词/提示词文本按 CC BY-NC 4.0 | 代码可商用（保留 MIT 声明）；文档可参考但不要原样商用其中的 NC 文本/素材 |

**一条链原则**：成片是上述各层的“组合作品”。商业使用需要**每一层都过关**，不能把各层许可做“多数表决”或只取最宽松的。只要还含 1 张 Qwen-Image 2.1 关键帧或仓库里的 NC 资产，整片就不能作为商业交付。

---

## 3. 逐项清单：每一个模型、工具、字体到底怎么授权

### 3.1 本片实际用到的 9 个权重文件（均不在仓库中）

| # | 文件（ComfyUI 目录） | 上游模型 / 性质 | 2026-12-27 许可结论 | 商用判定 | 关键条件 / 说明 | 是否进入成片 |
|---|---|---|---|---|---|---|
| 1 | `yue2_3b_int8_convrot.safetensors`（`models/checkpoints`，3.69 GiB） | `m-a-p/YuE2-3B` 的 INT8 打包；YuE2-3B（约 4B，full 模式出 ABC+人声+伴奏） | **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**；代码 Apache-2.0 | 🟡 个人创作者输出可商用；公司需授权 | 个人以个人身份可发布/出售/授权/变现生成音频（含交付客户），无版税；不得再分发/出售权重本身；公司商业使用权重需联系作者；输出署名鼓励但非必需；需守 responsible-use | ✅ 音轨（歌曲/人声/母带） |
| 2 | `qwen_image_2.1_int8_convrot.safetensors`（`models/diffusion_models`，6.76 GiB） | `Qwen/Qwen-Image-2.1` Base 的 INT8 打包 | **Qwen Research License Agreement（qwen-research）** | 🔴 不可商用 | 许可把 “Non-Commercial” 定义为 research or evaluation purposes only；任何商业用途须另行取得商业许可（`model-business@notice.qwencloud.com`）；输出所有权条款未明确，公开表态不等于改许可 | ✅ 24 张关键帧 |
| 3 | `qwen3vl_8b_int8_convrot.safetensors`（`models/text_encoders`，8.71 GiB） | `Qwen/Qwen3-VL-8B-Instruct` 的 INT8 打包，作 Qwen-Image 2.1 文本编码器 | 上游 **Apache-2.0**；Comfy-Org 打包仓若另有 LICENSE 以其为准 | 🟢 上游权重可商用 | 单独使用官方权重时保留 Apache 2.0 的 LICENSE / NOTICE；在本片它只是 Qwen-Image 2.1 的条件编码器，**不能解除主模型的 Research License**；商用替换时直接从 Qwen 官方仓库取权重最稳妥 | ✅ 关键帧文本编码（间接） |
| 4 | `qwen_image_2.1_vae_bf16.safetensors`（`models/vae`，0.63 GiB） | Qwen-Image 2.1 配套 VAE | **Qwen Research License**（随 Qwen-Image 2.1 发布） | 🔴 不可商用 | 与主模型同属一套发布；换商用图像模型时 VAE 也要随之更换 | ✅ 关键帧解码 |
| 5 | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors`（`models/diffusion_models`，17.44 GiB） | Lightricks **LTX-2.5 22B distilled** NVFP4 | **LTX-2.x Community License**；代码 Apache-2.0 | 🟡 有条件免费商用 | 主体及关联方年营收 < 1000 万美元：可商用（含输出），须守 Attachment A（含公开传播 AI 披露、不得直接做竞品、不得用于训练竞品/其他模型、不得绕过安全措施）；≥ 1000 万美元须签付费商业协议；Lightricks 不主张用户输出所有权 | ✅ 24 段镜头 |
| 6 | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`（`models/text_encoders`，14.32 GiB） | **Gemma 4 12B** + LTX-2.5 专用投影（proj）的 INT8 打包 | **Gemma 4 基座 Apache-2.0**；LTX 专用 proj/打包部分按 **LTX-2.x Community License** 处理 | 🟢/🟡（看打包部分） | Gemma 4 本身已是商业友好 Apache-2.0（Google 2026-04-02）；若单独使用官方 Gemma 4 权重，保留 Apache 声明即可；本文件名含 `with-proj-ltx-2.5`，随 LTX 仓库分发，商用按 LTX 条件走更稳 | ✅ 镜头文本编码 |
| 7 | `ltx-2.5-video-vae-bf16.safetensors`（`models/vae`，1.37 GiB） | LTX-2.5 视频 VAE | **LTX-2.x Community License** | 🟡 同上 | 随 LTX-2.5 发布；不得单独再分发权重，除非遵守 LTX 条款 | ✅ 镜头解码 |
| 8 | `ltx-2.5-audio-vae-bf16.safetensors`（`models/vae`，0.34 GiB） | LTX-2.5 音频 VAE | **LTX-2.x Community License** | 🟡 同上 | 已安装/加载但**成片没有采用 LTX 生成的环境声**（成片音轨只有 YuE2 歌曲）；不进入成片，不产生额外输出权利 | ❌ 未进入成片 |
| 9 | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`（`models/latent_upscale_models`，0.93 GiB） | LTX-2.5 潜空间 ×2 放大器 | **LTX-2.x Community License** | 🟡 同上 | 二阶段流程：960×544 基座 →×2→ 1920×1088 精修 | ✅ 镜头放大 |

> 准确文件名、字节数、SHA-256 见 `data/model_manifest.json`；结构化许可字段见 `data/license_inventory.json`。

### 3.2 选型池：音乐模型（4 个可商用 + YuE2 对照）

| 模型 | 2026-12-27 许可快照 | 商用分类 | 条件 / 义务（重点） | 本项目实测表现与用法建议 |
|---|---|---|---|---|
| **ACE-Step 1.5 XL Turbo** | **MIT**（代码、权重、VAE、5 Hz LM）；Qwen3-1.7B planner 与 Qwen3-Embedding-0.6B 文本编码器为 **Apache-2.0**；部分发布使用 Apache-2.0 共享文本编码器 | 🟢 **完全免费商用** | 无营收门槛、无界面标注要求、无地域限制；再分发代码/权重时保留 MIT 版权与许可声明；第三方组件保留各自声明；输出仍须自行承担版权/相似性/平台 AIGC 标识责任 | 30 s 器乐最快档；约 60 s 人声“0 秒起唱”，但情绪推进/风格贴合不如 YuE2（见 [02 §3](02-model-selection.md)）。**只测过短片段，未做 1.5–2 分钟完整歌 + 3 seed 抽卡；下一支商业歌应先补完整时长实测** |
| **YuE2-3B** | **CC BY-NC 4.0 + Individual Creator Permission（2026-09-16）**；代码 Apache-2.0 | 🟡 个人创作者输出可商用；公司需授权 | 见 §3.1 #1。**不是**无条件开源；个人创作与商业实体（公司、团队以组织名义）边界按官方许可判断；不建议公司主体沿用 | 本片采用：中文咬字/旋律最贴《山风跑过的地方》风格；若你是个人创作者可保留，否则换 ACE-Step 或取得商业许可 |
| **MiniMax Music 3** | **MiniMax-Music3 Community License** | 🟡 有条件免费商用 | 你及关联方年总营收 ≤ 2000 万美元可免费商用；超过须提前通过 `api@minimax.io` 取得书面授权；商业产品或服务界面需显著显示 **“MiniMax-Music3”**；公开释放的 AI 生成音乐应清楚标注为机器生成；向第三方提供生成服务需实施合理防护；许可文本未设地域排除（以最新原文为准）；不得用于训练其他模型 | 人声柔、气息感强、前奏约 17 s；30 s 器乐与 60 s 人声均可用；未做完整 1.5–2 分钟中文歌抽卡 |
| **ACE Music V1 Flash** | 代码 Apache-2.0；权重 **ACE Music v1 Flash Community License** | 🟡 有条件免费商用 | 你及关联方过去 12 个月总营收 < 50 万美元可免费商用；超过后在 30 天内通知授权方，并仅有 90 天过渡期，之后须另签书面许可；将模型作为**主要目的为生成音乐的服务/API/应用**对外提供，任何营收规模都需另签授权；公开产品须显示 **“ACE Music”** 并链接 `acemusic.ai`（单独音频文件不需要链接）；不得用权重或输出训练其他 AI；不得模仿真实歌手嗓音 | 60 s 人声女声清晰靠前、推进规整；未做完整时长测试 |
| **Stable Audio 3 Medium** | 权重 **Stability AI Community License**；推理代码 MIT；**T5Gemma 文本编码器按 Gemma Terms of Use**；训练数据另有多层授权 | 🟡 有条件免费商用 | 你及关联方年营收 < 100 万美元可免费商用；**商用须向 Stability 注册**；分发产品/衍生时须附许可副本与指定 attribution 文本（“This Stability AI Model is licensed under the Stability AI Community License, Copyright © Stability AI Ltd.”）；遵守 AUP；不得用输出改进其他基础生成模型；Stability 声明“as between you and Stability, you own outputs”（以适用法律允许为限）；T5Gemma 编码器另受 Gemma Terms 约束 | 只测过 30 s 器乐，未测人声；层数多（权重/代码/编码器/训练数据四层），较麻烦 |

> **选型结论**：想“零门槛、完全免费商用”，选中 **ACE-Step 1.5 XL Turbo**（但必须补完整歌实测）。若要更贴 YuE2 的中文民谣质感且能接受条件：个人创作者可申请/依 YuE2 Individual Creator Permission 商用；公司/团队选 **MiniMax Music 3**（<$20M + 界面标注）或 **ACE Music V1 Flash**（<$500k + 链接），或购买 YuE2 商业许可。

### 3.3 选型池：图像模型（11 个横评 + 2 个 Apache-2.0 后备）

| 模型 | 本项目横评档位 / 中位耗时（1024²） | 2026-12-27 许可快照 | 商用分类 | 条件 / 备注（面向下一支内容） |
|---|---|---|---|---|
| **Qwen-Image 2.1 Base** | **S** / 13.6 s | **Qwen Research License** | 🔴 不可商用 | 本片选用；只允许研究/评估，商用需单独商业许可；**下一支商业内容不要再用** |
| **Qwen-Image 2.1 Turbo** | A+ / 5.3 s | **Qwen Research License** | 🔴 不可商用 | 同 2.1 主许可；速度备选但不能商用 |
| **SenseNova U1.6（8B MoT + 8-step LoRA）** | **A+** / **3.1 s（最快并列）** | **Apache-2.0**（基座权重、LoRA 均为 apache-2.0） | 🟢 **完全免费商用** | **下一支内容的首选候选之一**：速度最快且 A+ 档，支持图生图/编辑与原生文字自修正；注意官方 92.28 分是 Lite/API 版本，不等于开源权重成绩；商用再跑一轮 16:9 风景/人物实测，确认 ComfyUI 打包组件许可 |
| **MOSS Image（5B Base/SFT）** | **A+** / 18.2 s | 权重 **Apache-2.0**；第三方组件保留各自许可（模型卡）；Comfy-Org 量化包需另看包装仓 LICENSE | 🟢 权重 Apache-2.0 | **下一支内容的首选候选之一**：你实测认为“效果最好”；长文本/字体渲染强；主要代价是 18.2 s 较慢；**若替换本片 24 张关键帧，优先用 MOSS-Image-SFT 的 16:9 出 30 张候选再选 24 张**；商用前核对 Comfy-Org 打包仓的 Qwen3.5 文本编码器 / FLUX.2 VAE 许可 |
| **Z-Image Turbo（6B）** | A/B+ / **4.6 s** | **Apache-2.0** | 🟢 **完全免费商用** | 完全免费商用里速度最快的 4.6 s 档之一；适合先批量出 3 主题 × 3 seed 抽卡；画质在本项目横评 A/B+，风景/人像是否够用要重测；16 GB 显存可跑 |
| **FLUX.3 Klein** | A / 7.5 s | **FLUX Kommunity License v1.0** | 🟡 有条件免费商用 | 个人及年营收（含关联方）< 500 万美元的机构：可免费商用生成输出；须做输出过滤/人工复核并做适用法律要求的 AI 披露；**不包含**商用微调/分发权重；≥ 500 万美元需购买许可；捆绑文本编码器/上采样器/参考代码 Apache-2.0；可作 Quality 备选 |
| **Krea 2 Turbo** | A / 12.1 s | **Krea 2 Community License v1** | 🟡 有条件免费商用 | 公司/关联方过去 12 个月总营收 < 100 万美元可免费商用（含输出）；Krea 不主张输出所有权；若分发微调/衍生模型，名称须以 “Krea 2 [Name]” 开头、附许可文本并约束下游；对外提供需内容过滤/人工复核；≥ 100 万美元需 Enterprise License |
| **MiniMax H3 Image** | A/B+ / 3.1 s | **MiniMax-H3-Image Community License** | 🟡 有条件免费商用 | 地域排除：**EU、英国、韩国、美国**（模型与生成图片均不得在当地使用/分发/展示；需另行申请）；在你及关联方年化营收 > 100 万美元、或向第三方提供托管服务时须事先书面许可；商用产品界面须显著显示 **“MiniMax-H3-Image”**；不得用输出训练其他模型；它与 H3 视频的 <$20M 门槛不同，是 <$1M 口径，按独立许可处理 |
| **Ideogram 4（本项目横评版本）** | 不推荐 / 27.4 s | **Ideogram 4 Non-Commercial** | 🔴 不可商用 | 本项目记录“现代主题 3 张全被 safety filter 拦截 + 非商用”，不推荐；**注意**：2026-12-10 新发布的 **Ideogram 4.6 Dev** 是另一套许可（`Ideogram 4.6 Non-Commercial`，允许年营收 < 100 万美元商用、但客户/雇主营收也计入，且不覆盖 API/托管服务，超过 100 万美元有 60 天过渡或另签）；不要把 4.6 的条件套到旧版 Ideogram 4，反之亦然 |
| **Fibo 2.0 Dev** | B+ / 31.8 s | 本次未核对到官方许可原文 | ⚪ 待核 | 使用前先看官方模型卡/仓库 LICENSE；不要凭“开源”二字的二手描述商用 |
| **Ming Image 0.1 Design** | B / 7.6 s | 本次未核对到官方许可原文 | ⚪ 待核 | 同上；且本项目评估风格化过强（偏 CG 娃娃），不优先 |
| **Qwen-Image-2512**（不在 11 个横评内，后备） | 未测 | **Apache-2.0**（官方 model card 标注） | 🟢 **完全免费商用** | 同门旧代（2025-12）仍为 Apache-2.0，适合熟悉 Qwen 提示词/工作流的团队；但画质与 2.1 有差距，且 20B 更大；商用前用 16:9 风景样例补测 |
| **Qwen-Image-Edit-2511**（不在 11 个横评内，后备） | 未测 | **Apache-2.0** | 🟢 **完全免费商用** | 编辑/改图用；不要与 Qwen-Image-2.1（Research）混用同一管线里的 2.1 权重 |

> **图像选型结论**：
> - **完全免费商用**：优先 **SenseNova U1.6**（3.1 s，A+）或 **MOSS Image-SFT**（A+，你最喜欢的效果，18.2 s）出 24 张关键帧；**Z-Image Turbo**（4.6 s）适合高吞吐抽卡；若不想换提示词生态可用 **Qwen-Image-2512**。
> - **愿意接受条件**：FLUX.3 Klein（<$5M）、Krea 2 Turbo（<$1M）可作质量备选，但都需处理输出复核/署名等义务。

### 3.4 选型池：视频模型（4 个实测 + 1 个已安装未测）

| 模型 | 本项目实测（5 s 同首帧 1344×768） | 2026-12-27 许可快照 | 商用分类 | 条件 / 备注（面向下一支内容） |
|---|---|---|---|---|
| **LTX-2.5 22B distilled NVFP4** | **92.5 s**，脸部最稳、镜头推进自然；两阶段可到 1920×1088@24fps | 权重 **LTX-2.x Community License**；代码 Apache-2.0 | 🟡 有条件免费商用 | 年营收（含关联方）< 1000 万美元可免费商用（含输出）；须守 Attachment A：公开传播需可理解的“机器生成”披露、不得直接用于竞品产品或服务、不得用于训练其他/竞品模型、不得绕过水印/安全；≥ 1000 万美元须付费商业协议；Lightricks 不主张用户输出所有权；本片采用；若你是个人/小团队且守条款，可作为高质量商业方案 |
| **MiniMax H3 FL2VA / FastH3 8-step** | 220.4 s / 214.3 s；画面稳但动作保守、FastH3 后段脸漂移 | **MiniMax H3 Community License**（FastH3 为其衍生，同样受限） | 🟡 有条件免费商用 | Applicable Territory 排除 **EU、英国、韩国、美国**；受限地区不得使用、运行、分发、展示模型或其 Outputs（需另行授权）；辖区内年营收 < 2000 万美元可免费商用，超过需书面授权；商业产品界面显著标注 **“MiniMax H3”**；公开传播需机器生成标识；不得用于训练其他模型；托管 API 与服务条款另算。**中国（上海）在适用地区内，但公开可访问的输出页面若被受限地区访问/展示仍可能触线，出海/全球发布要特别小心** |
| **Wan2.2 I2V 14B**（含 4-step SekoV1 LoRA 测试） | 111.5 s；832×480@16fps；身体动作最自然，但脸偏软、无原生音频 | **Apache-2.0**（Wan2.2 权重、代码、文本编码器、VAE、Lightning LoRA） | 🟢 **完全免费商用** | Wan-AI 声明不主张对生成内容拥有权利；无营收/地域/界面门槛；**代价是规格低（480p/16fps/无音频）且慢于 LTX**；可作为“零门槛全免费商用”链路的视频环节，但要做 1080p/24fps 需额外的 Apache-2.0 超分/插帧工具并重测；**本项目实测使用的第三方 SekoV1 LoRA 请单独核对其发布许可，正式零门槛方案用官方原版 Wan2.2 或官方 Apache-2.0 LoRA** |
| **HunyuanVideo 1.5 720p I2V** | 已安装，**未跑同题基准** | **Tencent Hunyuan Community License** | 🟡 有条件免费商用 | 地域排除 EU、英国、韩国（含输出）；月活 > 1 亿需另行申请许可；不得用输出改进其他模型；可商用但条件较多；未实测，不优先 |
| **Wan Animate 2 / 其他** | 不适用本片（需姿态/参考视频） | 本次未核对 | ⚪ 待核 | 若下一支内容需要角色动作迁移，单独查其模型卡/LICENSE |

> **视频选型结论**：实测模型里 **只有 Wan2.2 I2V 14B 是零门槛 Apache-2.0**，但画质规格明显低于 LTX；要 LTX 级质感就接受 LTX 社区许可的条件（年营收 < 1000 万美元）。MiniMax H3 有地域排除，做全球发布或面向美/欧/英/韩受众时不要选。

### 3.5 工具链：每个软件/运行库的许可与对输出的影响

| 工具 / 运行库 | 版本 / 位置 | 在流程中的角色 | 许可（2026-12-27 复核） | 是否影响成片版权 / 商用？ | 仓库是否分发 |
|---|---|---|---|---|---|
| **Python** | 3.13.14 | 运行全部脚本 | **PSF-2.0**（Python Software Foundation License v2） | 否，解释器输出不归 Python 许可 | 否 |
| **ComfyUI** | 0.49.1 | 01/04/05 的本地 HTTP 推理服务（`127.0.0.1:8188`） | **GPL-3.0** | 否；通过 HTTP 调用独立进程，不使脚本/工作流/成片变成 GPL 衍生作品。若修改 ComfyUI 并分发，须按 GPL 提供源码；本仓库不分发 | 否 |
| **PyTorch** | 2.15.0+cu132 | ComfyUI 推理后端 | **BSD-3-Clause** | 否 | 否 |
| **NVIDIA CUDA/cuDNN/cuBLAS 等** | PyTorch cu132 wheel 内置 | GPU 加速 | **NVIDIA 专有许可/EULA** | 否；不得单独再分发这些运行库 | 否 |
| **Pillow** | 13.0.0 | 字幕渲染、拼图、绘图 | **MIT-CMU / HPND** | 否，宽松可商用 | 否（pip） |
| **NumPy** | 2.5.5 | 字幕渐变/粒子/数值计算 | **BSD-3-Clause**（捆绑组件为 MIT/0BSD/CC0 等宽松许可） | 否 | 否（pip） |
| **imageio-ffmpeg** | 0.8.2 | 定位并调用 ffmpeg 二进制 | 包装库 **BSD-2-Clause**；wheel 内自带 ffmpeg 二进制另有其许可 | 否；仓库不分发 wheel/二进制 | 否（pip） |
| **FFmpeg** | 9.0.2-essentials_build（gyan.dev，Windows 静态构建） | 02 响度测量、03 母带、06 拼接、07 编码、08 派生 | **GPLv3**（该构建 `configure` 明确 `--enable-gpl --enable-version3`，含 x264/x265 等；上游主体是 LGPL-2.1+，启用 GPL 组件后整体为 GPL）。Linux 发行版自带的 ffmpeg 可能为 LGPL 或 GPL，取决于其构建参数 | 否；**用 ffmpeg 命令行生成的 MP4/FLAC 是输出，不受 GPL 传染**。若分发 ffmpeg 二进制（含随产品打包），须履行 GPLv3（提供源码/许可/声明）；本仓库不打包 | 否 |
| **faster-whisper** | `>=1.0`（本机实测） | 02 歌词对齐/ASR 质检 | **MIT** | 否；仅用于选稿与时间戳，不进入音轨 | 否（pip，可选） |
| **CTranslate2** | 随 faster-whisper | ASR 推理引擎 | **MIT** | 否 | 否 |
| **Whisper small 模型** | `faster-whisper` 转换版 | ASR 权重 | **MIT**（OpenAI Whisper 仓库） | 否 | 否 |
| **PyAV** | 随 faster-whisper | faster-whisper 解码音频（内置 FFmpeg 库） | **BSD-3-Clause**（其捆绑的 FFmpeg 库按 FFmpeg 许可） | 否 | 否 |
| **PowerShell** | 7.6.4 | 运行 `run_all.ps1` | **MIT** | 否 | 否 |
| **Git** | 2.56.1 | 版本管理（未推送到远程） | **GPL-2.0** | 否；仅作版本管理工具 | 否 |
| **PyYAML** | 打包校验时使用 | 验证 `CITATION.cff` 语法 | **MIT** | 否 | 否 |
| **Windows 11** | 本机系统 | 运行环境 | Microsoft 专有 EULA | 否，系统本身不约束输出 | 否 |
| **ComfyUI-LTXVideo / ComfyUI-GGUF / ComfyUI-Manager** | 已安装但本流程**未使用** | — | 各自上游许可 | 不进入本片，无影响 | 否 |

> **工具链结论**：本片用到的工具在“**本地调用、不把二进制/源码打包进仓库或商业交付物**”的方式下，不会给成片带来 GPL/版权负担；唯一需要注意的两件事是：① 不要直接分发 ffmpeg 二进制（GPLv3）或修改版 ComfyUI（GPL-3.0）而不履行相应义务；② 若未来把脚本打包成 SaaS 或分发给客户，ComfyUI 的 GPL-3.0 不要求你的独立脚本开源（HTTP 调用不是链接），但若分发修改版 ComfyUI 则要开源其修改部分。

### 3.6 字体：成片里的字来自哪里、能不能商用

| 字体 / 回退项 | 本片用途 | 许可 / 版权 | 商用判定 | 说明 |
|---|---|---|---|---|
| **`simkai.ttf`（中易楷体 / KaiTi）** | 歌词、片头片尾主标题 | Windows 系统自带；Microsoft/中易版权；系统 EULA，**不可再分发** | ⚠️/🔴 不建议用于需要明确商业授权的成片；建议替换 | 仓库未打包字体；成片里是渲染后的字形像素，不是字体软件；但不同法域对“用系统字体做商业标题/字幕”的解释不同，商业发行前换 OFL 字体最干净 |
| **`msyh.ttc` / `msyhbd.ttc`（微软雅黑 / 粗体）** | 顶部小标、署名、AI 标识、总览图标题 | Microsoft 版权；**不可再分发** | 同 simkai，建议替换 | 同上 |
| **`ukai.ttc`（AR PL UKai）** | `config.py` 的 Linux 楷体回退 | **Arphic Public License** | 🟡 允许商用，但再分发/修改字体需遵守 APL 条款 | 仅在 Linux 未指定 `SIMKAI_FONT` 时作为候选；不如 OFL 简洁 |
| **Noto Serif CJK / Noto Sans CJK（思源宋体 / 思源黑体）** | 推荐替代（`config.py` 候选；可用 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` 指定） | **SIL Open Font License 1.1** | 🟢 **完全免费商用** | 可随产品分发、可嵌入、可商用；唯一限制是不得单独出售字体本身、修改版须保留许可并遵守保留字体名（RFN）规则；**下一支商业内容首选** |
| **霞鹜文楷 LXGW WenKai** | 备用替代（需自行下载安装、通过环境变量指定） | **SIL OFL 1.1** | 🟢 **完全免费商用** | 楷体风格最接近本片；OFL 1.1；非常适合民谣/古风歌词字幕 |
| **`wqy-zenhei.ttc`（文泉驿正黑）** | `config.py` Linux 回退 | **GPLv2 + 字体嵌入例外** | 🟡 可商用/嵌入，但再分发字体须遵守 GPL；不如 OFL 省心 | 非优先 |
| **`PingFang.ttc` / `Songti.ttc`** | `config.py` macOS 回退 | Apple 专有系统字体，**不可再分发** | 不建议商用 | 与 Windows 字体同理；macOS 商用请改用 Noto CJK / 霞鹜文楷并设环境变量 |

> **替换方法（不改代码）**：设置 `SIMKAI_FONT`（歌词/标题楷体）、`MSYH_FONT`、`MSYHBD_FONT`（黑体/粗体）指向 Noto Serif CJK / Noto Sans CJK / 霞鹜文楷的 `.ttf/.ttc/.otf`；字体文件本身不要提交到仓库。换字体后 06→09 需重跑，成片 SHA-256 会变（这是正常的）。

### 3.7 内容来源与“没有用到的第三方素材”

| 内容 | 来源 | 第三方权利风险 | 结论 |
|---|---|---|---|
| 18 句歌词及同专辑 5 首歌词 | 本项目原创 | 无引用他人歌词、无采样、无翻唱 | 创作者享有原创文字著作权；仓库版本按 CC BY-NC 4.0 |
| 旋律 / 编曲 / 人声 | YuE2-3B 本地生成 | 无第三方采样；但可能与训练语料存在偶然旋律相似（所有生成音乐共有风险）；商用前建议做旋律相似度/版权复核 | 受 YuE2 输出许可与仓库 NC 双重约束 |
| 24 张关键帧 / 24 段镜头 | Qwen-Image 2.1 Base + LTX-2.5 本地生成；纯风景、无真实人物、无真实地标特写 | 无图库、无肖像、无商标 Logo；AI 生成物在部分法域可能难以取得独占著作权 | 受 Qwen Research + LTX 许可 + 仓库 NC 约束 |
| 字幕 / 图标 / 下划线 / 粒子 | `reproduce/overlay_engine.py` 用 Pillow 几何绘制 | 无第三方图标库、无 emoji、无字体图标 | 代码 MIT；成片按 CC BY-NC 4.0 |
| 3 张 SVG 流程图 / 封面 / 总览图 | 本项目自绘（SVG 手写 + Pillow 拼图） | 无第三方模板 | 仓库内容 CC BY-NC 4.0 |
| 选型评测测试图 | `records/selection/*.md` 只保留文字 | 测试图未打包，避免分发各模型许可未明的图像 | 无第三方图片随仓库 |
| 外部音乐 / 音效 / 素材库 / 真人肖像 / 图标库 | **未使用** | — | 无 |

> **AI 生成标识**：成片内已有片头“全流程本地模型生成”、片尾“AI 生成内容”与音频元数据 `artist=AI 生成 · YuE2-3B`；若换模型做商业版，记得同步改写标识中的模型名，并按发布地法规/平台规则勾选“AI 生成”。

---

## 4. 下一支内容怎么选：全链路“完全免费商用”决策表

### 4.1 什么才算“完全免费商用”

本页把“完全免费商用（零门槛）”严格定义为同时满足：

1. 权重/代码许可允许商业使用，**无年营收上限、无需另行申请/注册**；
2. **无地域排除**（不限制输出使用/展示地区）；
3. **无强制界面署名/品牌标注**（MIT/Apache 的版权声明只在再分发权重/代码时要求，不要求打在成片上）；
4. 无“不得做某类产品/不得训练其他模型”之外仍会卡住普通视频内容的限制（AUP 禁止违法/有害内容是所有模型通例，不视为门槛）。

**只要带一项条件，就归入“有条件免费商用（🟡）”。**

### 4.2 按环节的选型速查

| 环节 | 🟢 完全免费商用（零门槛） | 🟡 有条件免费商用（更好质量/更多选择） | 本片原用（现状） | 下一支内容建议 |
|---|---|---|---|---|
| **🎵 音乐（带人声）** | **ACE-Step 1.5 XL Turbo**（MIT；Qwen3 组件 Apache-2.0） | YuE2（个人创作者输出可商用，公司需授权）；MiniMax Music 3（营收 < $20M + 界面显示 “MiniMax-Music3” + AI 标识）；ACE Music V1 Flash（营收 < $500k + “ACE Music”链接，不得做音乐生成服务）；Stable Audio 3 Medium（营收 < $1M + 注册 + attribution + T5Gemma Gemma Terms） | YuE2-3B（个人可用 / 公司需授权；仓库版 NC） | **零门槛路线**：ACE-Step 1.5 XL Turbo，先补 1.5–2 分钟完整中文歌实测；如果要保 YuE2 的质感且是个人创作者，可在新版本沿用 YuE2 并按 Individual Creator Permission 处理；公司走 ACE-Step 或 MiniMax Music 3 |
| **🖼 关键帧** | **SenseNova U1.6**（Apache-2.0，3.1 s，A+）；**MOSS Image-SFT**（权重 Apache-2.0，A+，18.2 s，你最喜欢）；**Z-Image Turbo**（Apache-2.0，4.6 s，A/B+）；**Qwen-Image-2512 / Edit-2511**（Apache-2.0，未测） | FLUX.3 Klein（A，<$5M + 输出复核/AI 披露）；Krea 2 Turbo（A，<$1M + 命名/过滤义务）；MiniMax H3 Image（地域排除 + <$1M + 界面标注）；Ideogram 4.6 Dev（<$1M，客户营收计入，托管需另签） | Qwen-Image 2.1 Base（Research，🔴 不可商用） | **零门槛路线**：先跑 **MOSS-Image-SFT + SenseNova U1.6 + Z-Image Turbo** 三家各 3 主题 × 3 seed 的同题小横评（预算约 3 模型 × 9 张），选出风景/歌词意境最好的一张体系，再扩 24 镜；预算紧就直接 MOSS（画质优先）或 SenseNova（速度优先） |
| **🎬 视频（16:9 图生视频）** | **Wan2.2 I2V 14B**（Apache-2.0，零门槛，但 480p/16fps/无原生音频、脸偏软、111.5 s 较慢） | LTX-2.5 22B（<$10M + 条件，最佳质量）；MiniMax H3 / FastH3（地域排除 EU/UK/US/KR + <$20M + “MiniMax H3”，衍生同样受限）；HunyuanVideo 1.5（地域排除 EU/UK/KR + 1 亿 MAU 门槛，未测） | LTX-2.5 22B（🟡 有条件） | **零门槛路线**：只有 Wan2.2 I2V 14B；接受 480p/16fps 后，可用 Apache-2.0 的超分/补帧工具升到 1080p/24fps（超分/补帧模型需另核许可），或自行评估最新 Apache-2.0 视频模型。**若你是年营收 < $10M 的个人/小团队**：LTX-2.5 + 守条件是最稳妥的高质量选择；不要用 MiniMax H3 面向美/欧/英/韩发布 |
| **✍️ 字体** | **Noto Serif CJK / Noto Sans CJK / 霞鹜文楷 LXGW WenKai**（均 SIL OFL 1.1） | — | Windows 中易楷体 + 微软雅黑（专有，仓库不分发） | 全部换 OFL；通过 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` 指定；字体文件不入库 |
| **🧰 工具链** | Python（PSF-2.0）、PyTorch（BSD-3）、ComfyUI（GPL-3.0，服务调用）、Pillow（HPND）、NumPy（BSD-3）、imageio-ffmpeg（BSD-2 包装器）+ ffmpeg（GPLv3 构建，命令行调用） | — | 与左列相同 | 保持“本地运行、不分发二进制/修改版 ComfyUI”；若分发 ffmpeg 二进制，履行 GPLv3；若提供 SaaS，确认 ComfyUI 的 GPL 不约束你独立脚本（HTTP 调用） |
| **🔍 质检 / 字幕对齐** | faster-whisper（MIT）+ Whisper small（MIT）+ CTranslate2（MIT）+ PyAV（BSD-3） | — | 与左列相同 | 可继续用；不进入成片 |
| **📜 代码 / 模板** | 本项目 `reproduce/` 脚本（MIT） | — | MIT | 保留 LICENSE 声明；但 `shots_data.py` 里的旧歌词/提示词是 CC BY-NC 4.0，商业项目请重写自己的歌词与提示词 |

### 4.3 三条可直接套用的“商用组合”

| 组合 | 音乐 | 关键帧 | 视频 | 字体 | 商用性质 | 适用 |
|---|---|---|---|---|---|---|
| **A · 零门槛全免费商用** | ACE-Step 1.5 XL Turbo（MIT） | MOSS-Image-SFT / SenseNova U1.6 / Z-Image Turbo（Apache-2.0） | Wan2.2 I2V 14B（Apache-2.0）+ 可选 Apache 超分/补帧 | Noto CJK / 霞鹜文楷（OFL） | 🟢 全部零门槛（仅保留再分发时的版权/许可声明） | 公司、团队、任何想“完全免费商用”的新内容；接受视频需补测/升规格或画质降级 |
| **B · 个人创作者高质量商用（有条件）** | YuE2-3B（Individual Creator Permission，个人输出可变现）或 ACE-Step（零门槛） | MOSS-Image-SFT / SenseNova U1.6（Apache-2.0） | LTX-2.5（年营收 < $10M + 守 Attachment A） | Noto CJK / 霞鹜文楷（OFL） | 🟡 个人可走通、需守条件；保留个人身份与营收证明 | 个人创作者、小工作室；成片质量最接近本片，但需要替换关键帧与字体、重新合成，且不能复用本仓库 NC 资产 |
| **C · 公司/品牌高质量商用（多数有条件）** | ACE-Step（零门槛）或 MiniMax Music 3（<$20M + UI 标注）或 ACE Music V1 Flash（<$500k + 链接） | MOSS-Image-SFT / SenseNova U1.6（Apache-2.0）或 FLUX.3 Klein（<$5M） | LTX-2.5（<$10M + 条件）或 MiniMax H3（非排除地区 + <$20M + 标注） | Noto CJK / 霞鹜文楷（OFL） | 🟡 需逐项满足条件、留存授权证据；超过门槛须付费 | 有营收但 < 门槛的公司；发布前让法务/合规复核 |

> **重要提醒**：组合 A 是唯一可以对外说“模型全链路零门槛免费商用”的组合（仍需自行确保歌词原创、无肖像/商标侵权、不抄袭旋律、平台合规）。组合 B/C 是“有条件免费商用”，不要宣传成“完全免费商用”。

### 4.4 换模型时改哪里（尽量不动 06–09）

| 要替换的环节 | 需要改的文件 | 下游可复用的步骤 | 注意 |
|---|---|---|---|
| 音乐 | `01_gen_song_yue2.py`（或新增生成脚本）；`data/song01.json` 的 `lyrics` 可保留（你自己的原创） | `02_check_song_asr.py`（换 FLAC 路径）、`03_master_song.py`、`06`–`09` | 新模型输出命名/采样率/声道不同：确认导出 48 kHz/16-bit stereo、目标时长 111–112 s；重新跑 ASR 与母带；避免使用 2 秒旧 NC 片段 |
| 关键帧 | `04_gen_keyframes.py`（工作流/模型名/节点）、`data/model_manifest.json` | `05`–`09` | 保持 24 张、1920×1088 PNG、固定 seed 可追溯；换模型后先小规模同题横评再全量；同步更新 `data/license_inventory.json` 的许可字段 |
| 视频 | `05_gen_shots.py`（工作流/模型名/帧数公式） | `06`–`09` | 目标 24 段、约 1920×1088、24 fps、`gen_len = 8n+1`；Wan2.2 若只有 480p/16fps，需额外的超分/补帧脚本接入 `06_build_base.py` 前 |
| 字体 | 环境变量 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` | `06`–`09` | 推荐 Noto Serif CJK（歌词/标题）+ Noto Sans CJK Bold（黑体）；换字后需重跑并核对字幕不溢出（可看 `assets/preview/subtitle_styles_6.jpg` 做样式参照） |
| 许可登记 | `data/license_inventory.json`、文档 | — | 每换一个模型/工具/字体，登记：名称、版本、文件 SHA、来源 URL、许可、商用分类、营收门槛、地域、署名/披露义务、复核日期、证据存放路径 |

### 4.5 新项目“许可闸门”九步清单

1. **先定主体身份**：个人创作者 / 公司（含关联方）/ 非营利；统计过去 12 个月总营收（不少许可按“你 + 关联方全部营收”计算，不只算本项目收入）。
2. **先定发行地区**：若面向全球公开网页，注意 MiniMax H3/H3 Image、HunyuanVideo 15 等“排除地区及输出”的条款；面向 EU/UK/US/KR 受众时直接排除这类模型。
3. **每个权重登记许可**：在 `data/license_inventory.json` 填写模型名、文件 SHA-256、上游 URL、许可名、商用分类（🟢/🟡/🔴）、门槛（营收/地区/界面/注册）、证据 URL 与核对日期；把官方 LICENSE 保存为本地 PDF/HTML 快照（不入库权重）。
4. **先选“零门槛”再考虑“有条件”**：默认全链路选 🟢（ACE-Step + MOSS/SenseNova/Z-Image + Wan2.2 + OFL + MIT 脚本）；只有当零门槛方案画质不够且你能明确满足条件时才用 🟡。
5. **字体先换 OFL**：在生成关键帧前就设好 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT`；不要在商业项目里使用 Windows/macOS 系统字体；不要把字体文件提交到仓库。
6. **重新实测**：换任何模型都要重跑同题小横评（3 主题 × 3 seed），不要拿本片排名直接当下一支的结论；记录耗时、VRAM、seed、prompt。
7. **别混旧素材**：新商业成片不要复用本仓库 `assets/` 里的关键帧、成片、预览、母带、候选、GIF、QA 图（全部 CC BY-NC 4.0）；歌词是你自己的原创文字，可单独复制到新项目，但不要连带复制旧音频/画面。
8. **合成后复核**：ASR 逐字核对、响度/真峰值、画面抽帧、AI 标识、旋律/歌词相似度人工复核、无真人肖像/商标；把许可证据一并归档。
9. **发布前再核一次官方 LICENSE**：本页核对日期是 2026-12-27；距离发布超过 1–2 个月或模型更新版本号，重新打开官方仓库看是否有新条款/新版本；如门槛/条件变化，重新登记再决定。

---

## 5. 证据来源（2026-12-27 复核）

> 以下为本次核对参考的官方页面/模型卡与少量二手汇总；官方许可原文优先。链接可能更新，商用前请重新打开并保存快照。

**本片实际权重与选型模型**

- YuE2-3B：<https://github.com/multimodal-art-projection/YuE>、<https://huggingface.co/m-a-p/YuE2-3B>（`MODEL_LICENSE`，Individual Creator Permission 日期 2026-09-16）；二手核对摘要：<https://yue2.online/license/>（2026-09-22）
- Qwen-Image 2.1：<https://huggingface.co/Qwen/Qwen-Image-2.1>（LICENSE 为 Qwen Research License Agreement）；许可解读：<https://www.genvidkit.com/blog/qwen-image-2-1-license>
- Qwen-Image-2512：<https://huggingface.co/Qwen/Qwen-Image-2512>（Apache-2.0）；Qwen-Image-Edit-2511：<https://huggingface.co/Qwen/Qwen-Image-Edit-2511>
- Qwen3-VL-8B-Instruct：<https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct>（Apache-2.0）
- LTX-2.x Community License：<https://static.lightricks.com/legal/ltx-2-open-weights-license-0.X.pdf>、<https://raw.githubusercontent.com/Lightricks/LTX-2/main/LICENSE-2_x>；LTX 帮助中心（2026-12-17 确认 LTX-2.x 适用于 LTX-2.5）：<https://help.ltx.io/hc/en-us/articles/37290270398610-Who-owns-the-content-I-create-with-LTX>
- Gemma 4（Apache-2.0）：<https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/>
- MOSS Image：<https://openmoss.ai/MOSS-Image/>、<https://www.moss.cn/models/moss-image>（权重 Apache-2.0；第三方组件保留各自许可）
- SenseNova U1.6：<https://www.modelscope.cn/models/SenseNova/SenseNova-U1.6-8B-MoT-LoRAs>、<https://github.com/OpenSenseNova/SenseNova-U1>（Apache-2.0）
- Z-Image Turbo：<https://huggingface.co/Tongyi-MAI/Z-Image-Turbo>（Apache-2.0）
- FLUX.3 Klein：<https://bfl.ai/blog/flux-3-image-klein/>（FLUX Kommunity License，<$5M 年营收）
- Krea 2：<https://raw.githubusercontent.com/krea-ai/krea-2/main/docs/KREA-2-COMMUNITY-LICENSE>、<https://www.krea.ai/docs/cn/user-guide/features/krea-2>（Community License，<$1M 年营收）
- MiniMax H3（视频）：<https://docs.comfy.org/zh/tutorials/video/minimax/minimax-h3>、<https://www.modelscope.ai/models/MiniMax/MiniMax-H3>；地域排除汇总：<https://news.sulat.com/2026/11/25/minimax-h3-family/>
- MiniMax H3 Image：<https://www.nextmodel.cn/knowledges/news/30431/>、<https://cyberax.com/ai-playbook/models/minimax-h3-image>（排除 EU/UK/US/KR；营收 > $1M 或托管服务需书面许可）
- Wan2.2：<https://docs.comfy.org/tutorials/video/wan/wan2_2>、<https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B>（Apache-2.0）
- HunyuanVideo 1.5：<https://raw.githubusercontent.com/Tencent-Hunyuan/HunyuanVideo-1.5/main/LICENSE>（Tencent Hunyuan Community License）
- ACE-Step 1.5：<https://github.com/ace-step/ACE-Step-1.5>、<https://huggingface.co/ACE-Step/acestep-v15-xl-turbo>（MIT；Qwen3-1.7B / Qwen3-Embedding-0.6B 为 Apache-2.0）
- MiniMax Music 3：<https://docs.comfy.org/tutorials/audio/minimax/minimax-music-3>、<https://huggingface.co/MiniMaxAI/MiniMax-Music3>（MiniMax-Music3 Community License）
- ACE Music V1 Flash：二手许可摘要（2026-12-12 起）：<https://i10x.ai/news/ace-music-v1-flash-open-source-local-music-model-license>、<https://opentools.ai/news/ace-music-v1-flash-open-source-ai-song-generator-local-install-license-guide>；官方 LICENSE 以 Hugging Face / GitHub 发布页为准
- Stable Audio 3 Medium：<https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models>、<https://stability.ai/license/>、<https://stability.ai/explainers/how-stable-audios-training-data-licensing-works>（含 T5Gemma 按 Gemma Terms）
- Ideogram 4 / 4.6 Dev：<https://news.sulat.com/2026/12/11/ideogram-open-weights/>；旧版 Ideogram 4 非商用许可：<https://raw.githubusercontent.com/ideogram-oss/ideogram4/master/model_licenses/LICENSE-IDEOGRAM-4-NON-COMMERCIAL>

**工具与字体**

- ComfyUI（GPL-3.0）：<https://github.com/comfyanonymous/ComfyUI>（仓库 LICENSE）
- FFmpeg 许可：<https://ffmpeg.org/doxygen/trunk/md_LICENSE.html>；本机实际版本输出为 `ffmpeg version 9.0.2-essentials_build-www.gyan.dev`，`configuration` 含 `--enable-gpl --enable-version3`（见 `records/verification/selftest_20261227.json` 环境记录）
- imageio-ffmpeg（BSD-2-Clause 包装器）：<https://pypi.org/project/imageio-ffmpeg/>
- faster-whisper（MIT）：<https://pypi.org/project/faster-whisper/1.2.0/>
- Python 3.13 许可（PSF-2.0）：<https://docs.python.org/3.13/license.html>
- NumPy（BSD-3-Clause）：<https://numpy.org/devdocs/license.html>
- Pillow（MIT-CMU / HPND）：<https://github.com/python-pillow/Pillow>（仓库 LICENSE）
- PyTorch（BSD-3-Clause）：<https://github.com/pytorch/pytorch>（仓库 LICENSE）
- Noto CJK / 思源字体（SIL OFL 1.1）：<https://github.com/notofonts/noto-cjk>
- 霞鹜文楷（SIL OFL 1.1）：<https://github.com/lxgw/LxgwWenKai>

---

## 6. 维护约定与模板

- 每次新增模型、工具、字体或版本升级，**先改 `data/license_inventory.json`，再改本页/README 的摘要**；`license_inventory.json` 是机器可读的单一事实源（本项目 Production 权重 + 选型池 + 工具 + 字体）。
- 原始 `records/`（生成日志、2026-12-16 选型记录、原始制作说明）是历史证据，**不修改**；如果旧记录里的许可表述与本章冲突，以本章与 `LICENSE-CONTENT.md` 的 2026-12-27 复核版为准，并在本页 §0 说明差异。
- 许可条款是动态的；至少每 3 个月或在每次商用发布前复核一次，复核后更新 `checked_at` 与来源 URL。

> 本页为工程整理，**不构成法律意见**；所有商用决策请以官方最新 LICENSE 原文及必要时专业法律意见为准。