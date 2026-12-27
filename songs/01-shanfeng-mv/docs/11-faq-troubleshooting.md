# 11 · FAQ 与故障排查

> 先给结论：**如果你只想看/听**，什么都不用装；**想复现画面**走路线 B（约 78 分钟，需要 24 GB 级 NVIDIA 显卡 + ComfyUI 0.49.1）；**想让整支 MV 从歌词重新长出来**走路线 C；**只想验证/重渲染成片**走路线 D（不需要 GPU，约 4 分钟）。
> 路线的完整定义见 [08 §1](08-reproduce-step-by-step.md)，报错速查见 [08 §8](08-reproduce-step-by-step.md)，本页是扩展版。

---

## 1. 常见疑问（按主题）

### 1.1 成片与数字

**Q1：成片到底是什么规格？“111.46 秒”和“111.4583”哪个对？**
A：都对，只是显示精度不同。精确时长 **111.4583 s**（= 2675 帧 ÷ 24 fps），原制作说明写 111.46 s 是四舍五入；ffprobe 打印 `Duration 00:01:51.46` 也是同一值。最终帧数 2675、1920×1080、24 fps、H.264 High yuv420p、AAC-LC 48 kHz 立体声 192 kbps、−16.0 LUFS、−1.9 dBTP、LRA 6.5 LU，大小 **252,892,526 字节**（约 241.2 MiB）。出处：`records/mv/final_verify.json`、`data/shotlist.json`。

**Q2：为什么 24 个镜头生成的 `gen_len` 合计 2760 帧，成片只有 2675 帧？少的 85 帧去哪了？**
A：LTX-2.5 的输出帧数必须满足 `8n+1`（例如 217、233、185…），而每镜在时间轴上需要的是 `target_frames`（如 s01 需要 214 帧）。设计 `gen_len = 8 × ceil((target_frames−1)/8) + 1`，生成总比需求多 0–7 帧；06 步用 ffmpeg `-frames:v target_frames` 精确截断，24 镜各取所需后拼成 2675 帧。多出来的 85 帧被丢弃，**不是丢帧或掉帧**。逐镜对照见 [04 §4](04-keyframes-qwen-image.md) 与 [05 §4](05-video-ltx25.md)。

**Q3：为什么不做 4K？明明 LTX-2.5 能出 4K。**
A：三条原因（[02 §2.1](02-model-selection.md)、[05 §7](05-video-ltx25.md)）：① 实测 4K 两阶段每 5 s 镜头要 290.8 s，24 镜光视频就要近 2 小时（1080p 是 60.3 分钟）；② 4K 峰值显存 **23.6 GB**，24 GB 卡上没有余量，任何后台程序都会 OOM；③ 这是发在 B 站/YouTube 的 16:9 民谣 MV，1080p 24 fps 是甜点，Qwen 关键帧原生 1920×1088 也刚好对齐。要做 4K 的改法见 Q17。

**Q4：为什么是 18 句歌词、111.44 秒？为什么不是更短或更长？**
A：s01 最早做过 10 句短版（3 个 seed，74.88–89.12 s，`records/music/drafts_asr_summary_short_10lines.json`），听感上刚进副歌就结束了，所以改为五段式（V1 4 句 + C1 4 句 + V2 4 句 + C2 4 句 + Outro 2 句 = 18 句）。YuE2 生成时 `max_duration≈120 s`，选定 seed 20262001 实际产出 111.44 s（人声 8.98–109.54 s，尾奏到 111.44 s），MV 时间轴就按这个时长 24 镜分配。

**Q5：为什么提示词里写的 BPM/调性，和 ABC 谱面实际的不一样？**
A：这是原始项目里就存在的事实（[03 §2.3](03-music-yue2.md)）：提示词只是写给模型的“风格提示”，YuE2 实际按它自己的 ABC 谱写（如 s01 提示词写 104 BPM / G major，ABC 头是 `Q:1/4=104`、`K:C`）。**选曲用的是 ASR 与听感，不是提示词里的 BPM**；ABC 头才是实际谱面。

**Q6：s01 三个候选为什么选 20262001？**
A：看四项硬指标（[03 §3.2](03-music-yue2.md)）：
- 20262001：avg 0.716 / cov 0.833 / 111.44 s / −14.53 LUFS / −0.51 dBTP → 健康，仅需 −1.47 dB 线性增益到 −16.0 LUFS / −1.98 dBTP；
- 20262002：avg 0.518 / cov 0.333 / TP **+0.12**（削波）→ 淘汰；
- 20262003：avg 0.462 / cov 0.389 / 首词 **28.36 s** 才开口 → 淘汰。
（20262001 的 ASR 首词被误标为 2.62 s 的 “Zither Harp” 纯器乐段，实际起唱 8.98 s；`asr_summary.json` 保留的是未修正的检测值，字幕起句使用人工校核后的 8.85 s。）

**Q7：为什么不用更“大牌”的模型？选型是怎么做的？**
A：2026-12-16 做了完整的本地实测（全部原始报告在 `records/selection/`，摘要与结论在 [02 · 模型与选型](02-model-selection.md)）：
- 图像：11 个模型 × 3 题材 × 3 seed = 99 张，同提示词对比。Qwen-Image 2.1 Base 评级最高（S，13.6 s/张），Turbo 5.3 s 但细节略逊，MOSS 18.2 s 质感好但更慢；最终选 **Qwen-Image 2.1 Base** 出 24 张关键帧（纯文本条件，无参考图）。
- 视频：同首帧同提示词约 5 s：LTX-2.5 **92.5 s**、Wan2.2 111.5 s、FastH3 214.3 s、MiniMax H3 220.4 s，且只有 LTX 支持**首帧锁定 + 潜空间 ×2 精修到 1080p 以上**；选 LTX-2.5 22B distilled NVFP4。
- 音乐：器乐 4 个免费商用模型（30 s）与人声 3 个可商用模型对比，ACE-Step 1.5 XL Turbo（MIT，零门槛完全免费商用）在器乐上速度最快，但人声表现与风格贴合不如 YuE2-3B；本片是带人声的中文民谣，最终用 **YuE2-3B**（权重 CC BY-NC 4.0 + 2026-09-16 Individual Creator Permission：个人创作者可商用输出，公司需授权；本仓库版按非商用发布；详见 [09](09-licenses-and-compliance.md) 与 [13](13-license-inventory.md)）。

### 1.2 模型、权重与显存

**Q8：9 个权重具体是哪 9 个？少了会怎样？**
A：见 [08 §3](08-reproduce-step-by-step.md) 与 `data/model_manifest.json`。简表：

| 编号 | 文件 | 放哪（ComfyUI 相对目录） | 用于 |
|---|---|---|---|
| 1 | `yue2_3b_int8_convrot.safetensors`（3.69 GiB） | `models/checkpoints/` | 01 歌曲 |
| 2 | `qwen_image_2.1_int8_convrot.safetensors`（6.76 GiB） | `models/diffusion_models/` | 04 关键帧 |
| 3 | `qwen3vl_8b_int8_convrot.safetensors`（8.71 GiB） | `models/text_encoders/` | 04 文本编码 |
| 4 | `qwen_image_2.1_vae_bf16.safetensors`（0.63 GiB） | `models/vae/` | 04 VAE |
| 5 | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors`（17.44 GiB） | `models/diffusion_models/` | 05 LTX 主干 |
| 6 | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`（14.32 GiB） | `models/text_encoders/` | 05 文本编码 |
| 7 | `ltx-2.5-video-vae-bf16.safetensors`（1.37 GiB） | `models/vae/` | 05 视频 VAE |
| 8 | `ltx-2.5-audio-vae-bf16.safetensors`（0.34 GiB） | `models/vae/` | 05 音频 VAE |
| 9 | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`（0.93 GiB） | `models/latent_upscale_models/` | 05 ×2 精修 |

（准确文件名以 `data/model_manifest.json` 为准；00 预检按 ComfyUI 搜索路径找，缺哪个会列为 WARN 并给出应放子目录，**不会阻止 07→09 离线路线**。）

**Q9：24 GB 显存够吗？会 OOM 吗？**
A：参考机 RTX 5090 Laptop 24 GB：04 产出 1920×1088 单张、05 两阶段 1080p 视频全部 24 镜都在本机跑通（原始记录没有单列 1080p 的峰值显存；4K 测试实测峰值 23.6 GB，见 [05 §7](05-video-ltx25.md)）。建议：04/05 运行时关掉浏览器硬件加速、游戏、其它 ComfyUI 任务；05 每镜结束 ComfyUI 会释放部分显存，若连续几镜后 OOM，**重启 ComfyUI 后直接重跑原命令**，已完成的镜会 `SKIP` 续跑（`--force` 才重抽）。小于 24 GB 的卡可尝试降 `gen_len` 或把 Stage A 降到 768×432（未在仓库验证，质量/显存需自测）。

**Q10：权重下载不下来 / 找不到 `C:\comfyui-models`？**
A：本仓库**不分发权重**（体积大且各有许可）。三个办法：① 把权重放到 `COMFYUI_DIR/models/<子目录>/`；② 建软链/junction 到已有目录；③ 在 `reproduce/config.local.json` 或环境变量里改 `COMFYUI_DIR`。`00_preflight.py` 会在 `COMFYUI_DIR`、`C:\comfyui-models`、`<repo>/models` 三处找并比对 SHA-256（见 [08 §3–§4](08-reproduce-step-by-step.md)）。路径找得到但哈希不一致 → 文件下错/下坏，重新下载。

**Q11：我能不能不用 ComfyUI，只用脚本？**
A：可以——路线 D：只需 ffmpeg + Pillow + NumPy + 楷体/雅黑字体（Windows 自带），把已有的 `base_timeline.mp4` 放到 `outputs/edit/`，依次跑 `07 → 08 → 09`，无需 GPU、无需 ComfyUI。本次 2026-12-27 就是这样复跑出与原始成片逐字节相同的 MP4（221.2 s，SHA-256 `10d5ca20…46a8f8`）。若只想校验一个现成 MP4：放到 `outputs/final/山风跑过的地方_MV_1080p.mp4` 只跑 `09`。

### 1.3 资产、预览与发布

**Q12：仓库里为什么没有 1080p 成片和 24 段原始镜头？**
A：原始成片 241.2 MiB，单文件超过 GitHub 的 100 MiB 硬上限；24 段镜头 + 24 张 PNG + base_timeline 又是数百 MB。仓库只放 **720p 预览**（`assets/preview/preview_720p.mp4`：1280×720、24 fps、H.264 High yuv420p 约 1473 kb/s、AAC-LC 48 kHz 立体声约 113 kb/s、时长 111.46 s，CRF 29，约 21 MB）、关键帧 JPG 副本、音频（选定母带 FLAC/MP3 + 3 个 s01 候选 MP3 + 其余四首 MP3）与全部文字记录。原始 1080p 成片请见 Release 或自行按路线 B/D 重建（发布大文件的三种做法见 [12 §3](12-publish-to-github.md)）。

**Q13：预览是 720p，字幕/画质会和成片不一样吗？**
A：预览只是把成片按 1280×720、CRF 29 重编码了一遍（音轨转成 AAC 约 113 kb/s），**时间轴、字幕内容与位置、运镜、音轨内容完全相同**，只是细节锐度与音频码率略低。1080p 原片规格见 Q1，字幕/关键帧细节用 `assets/keyframes_jpg/` 与 `assets/qa/` 看全分辨率局部。

**Q14：仓库里的图片/音频/字体可以随便用吗？**
A：**不全是**。代码（`reproduce/` 脚本）是 MIT；文档、提示词、关键帧、MV、歌曲等**内容**是 CC BY-NC 4.0（本仓库版本禁止商业使用，需署名）；Windows 字体不随仓库分发；各模型权重受各自许可约束：**Qwen-Image 2.1 是 Qwen Research License（仅研究/评估，不可商用）**；YuE2 是 CC BY-NC 4.0 + 个人创作者许可（个人输出可商用，公司需授权）；LTX-2.5 是 LTX-2.x 社区许可（年营收 < 1000 万美元有条件免费商用）；Qwen3-VL 8B 上游与 Gemma 4 都是 Apache-2.0。完整逐项清单、输出授权链与替代方案见 [09 · 许可与合规](09-licenses-and-compliance.md)、[13 · 逐项许可与“完全免费商用”选型](13-license-inventory.md)、[LICENSE-CONTENT.md](../LICENSE-CONTENT.md) 与 `data/license_inventory.json`。一句话：**想商用，不要直接使用本仓库版本的歌曲/关键帧/成片；至少要换掉 Qwen-Image 2.1 关键帧与 Windows 字体；想要全链路零门槛免费商用，按 docs/13 §4 用 ACE-Step + MOSS/SenseNova/Z-Image + Wan2.2 + OFL 字体重做**。

### 1.4 复现结果与确定性

**Q15：我跑出来 SHA-256 和成片不一样，算失败吗？**
A：**不算**，除非你严格满足字节级复刻的全部条件。`09_verify_final.py` 会给出 7 项独立检查：`is_mp4_h264`、`size_1920x1080`、`fps_24`、`has_aac_audio`、`frames_exact`（=2675）、`loudness_near_-16`（|I+16.0|≤0.6）、`true_peak_safe`（≤−1.0 dBTP）；**7 项全 true + `all_ok: true` 就是复现成功**。`matches_reference_sha256: true` 只是额外奖励，要求同时满足：相同 `base_timeline.mp4`（逐字节）、相同母带 FLAC（`5d314dc2…4b034b`）、仓库 `records/music/asr_s01_seed20262001.json`、**Windows 原版 simkai.ttf/msyh.ttc**、ffmpeg 9.0.2（Lavf/Lavc 63.1.102）。换字体（Linux 回退字体）、换 ffmpeg 小版本、重跑了 04/05，都会让 hash 变但 7 项仍可全 true。

**Q16：01/04/05 重跑会得到一模一样的歌/关键帧/镜头吗？**
A：不保证逐字节一致，也不强求：这几步经过 GPU 浮点推理、VAE、采样器实现、显卡/驱动/ComfyUI 版本，同一 seed 下语义、构图、内容高度接近，但像素/采样噪声可能有细微差别；LTX 的 NVFP4 kernel 也可能随驱动变化。**真正的“锚点”是 02/03/07–09**：03 的母带、07 的音画合成/编码在输入相同的情况下逐字节可复现（本次已验证）。如果你用重跑出来的 04/05 结果继续 06→09，成片会是 “同款不同 hash” 的合格 MV。

**Q17：想改分辨率 / 换成竖屏 9:16 / 做 4K，要动哪里？**
A：这不是“改一个数字”的事，但路线是清楚的：
- **竖屏 9:16（1080×1920）**：改 `reproduce/shots_data.py` 的画布常量（`W/H` 及 `OUT_W/OUT_H`，让 06 从 1088 宽裁成 1080 宽，左右各去 4 px）；`04_gen_keyframes.py` 里 `EmptyLatentImage` 的宽高改为 1088×1920；`05_gen_shots.py` Stage A 改为 544×960（×2 精修后自动到 1088×1920；该脚本里 1920/1088 的日志常量也顺手改）；`09_verify_final.py` 的分辨率断言改为 `1080x1920`；**字幕引擎的坐标/字号/分行在 `overlay_engine.py` 里按 1920×1080 硬编码，需要整体重排（工作量最大的一步）**。以上组合未在仓库验证，需自行逐步试跑。
- **4K（3840×2160）**：参考 [02 §2.1](02-model-selection.md) 与 [05 §7](05-video-ltx25.md) 的 4K 测试参数（分阶段 2 s 精修最划算，290.8 s / 5 s 镜头，峰值 23.6 GB）；24 镜约 2.3 小时 + 显存无余量；Qwen 关键帧要改 `EmptyLatentImage` 到 3840×2176（16 的倍数）；字幕坐标/字号同样需重排。未验证。建议先把 1080p 跑通再升级。
- **只换歌/换题材**：换 `data/song01.json` 的 `style_prompt`/`lyrics_block` 与 `reproduce/shots_data.py` 的 24 镜 `motion`/歌词（或直接编辑 `data/shotlist.json` 并同步 `shots_data.py`），再跑路线 C。注意：字幕逐字时间依赖 ASR 输出结构 `segments[].words[]`，你的新歌要跑 `02` 生成对应文件。

**Q18：只换背景音乐/重新调响度可以吗？**
A：可以。母带只是一条 48 kHz 立体声 FLAC：把替换的 FLAC 放到 `outputs/audio/01_山风跑过的地方.flac`（07 优先读这里，其次才是仓库自带 `assets/audio/song01_final.flac`；若想永久改名，编辑 `reproduce/config.py` 的 `_resolve_song_flac()` 查找列表）后跑 `07 → 08 → 09`。但 09 的 `loudness_near_-16` 要求整体响度在 −16.0±0.6 LUFS、真峰值 ≤−1.0 dBTP；换歌后请先用 `03` 或 ebur128 调到该范围。另注意字幕时间轴是按原唱逐词对齐的，换歌后需要重新做 ASR 时间戳并更新 18 句区间，否则会“歌词比人声早/晚”。

---

## 2. 故障排查（按阶段）

> 先在终端看**最一行**打印：脚本大多以 `XX_YYY` 大写错误码开头（如 `COMFYUI_UNREACHABLE`、`FRAME_COUNT_MISMATCH`）。旧版本文档的速查表见 [08 §8](08-reproduce-step-by-step.md)；以下按阶段展开。

### 2.0 通用

| 现象 | 原因 / 排查 | 解决 |
|---|---|---|
| `python` 不是 3.13 或 `ModuleNotFoundError: PIL/numpy` | 用了系统 Python 而不是 ComfyUI venv | 激活正确 venv（如 `C:\comfyui\venv\Scripts\python.exe`）或 `python -m pip install -r reproduce/requirements.txt` |
| 中文路径/文件名显示乱码 | 旧版 PowerShell/CMD 代码页 | 用 Windows Terminal 或 `chcp 65001`；脚本本身内部用 UTF-8 读写，不受影响 |
| 设置 `SHANFENG_OUTPUTS` 后脚本找不到上一步产物 | 两步用了不同输出目录/不同终端 | 在**同一个终端**设置环境变量后依次跑；或写进 `reproduce/config.local.json`（§[08 §2.3](08-reproduce-step-by-step.md)） |
| 输出目录里同时有仓库默认资产与自己新生成的文件 | 07 的查找优先级：`outputs/audio/` 优先于 `assets/audio/`，`outputs/records/asr_…json` 优先于 `records/music/` | 想要“用仓库自带母带/ASR”，确认 `outputs/audio/` 下没有旧文件，或删掉/改名；`00_preflight.py` 会打印各路径最终解析结果 |

### 2.1 00 预检

| 现象 | 原因 | 解决 |
|---|---|---|
| 00 打印 `WARN` 说 ComfyUI 离线 | 8188 没开 | 只跑 02/03/06–09（路线 D）可忽略；要跑 01/04/05 请先启动 ComfyUI |
| 00 列出多个权重 `MISSING`（WARN） | 权重没放对目录 | 对照 Q8 表放到 `COMFYUI_DIR/models/<子目录>/` 或用 `models/` 软链；只跑离线路线可忽略画面/歌曲权重（03 需 ffmpeg，07 需字体） |
| 00 显示 `SHA MISMATCH` | 权重文件损坏/版本不同 | 重新下载；`data/model_manifest.json` 里有精确字节数与 SHA-256 |
| 00 不是 `READY` | 检查 `FFMPEG` / 字体 / Python 依赖 | 看 00 的 FAIL 行逐项修复；`READY` 表示必需依赖就绪 |

### 2.2 01 歌曲生成（ComfyUI + YuE2）

| 现象 | 原因 | 解决 |
|---|---|---|
| `COMFYUI_UNREACHABLE http://127.0.0.1:8188` | ComfyUI 没启动或端口不对 | 启动 ComfyUI 0.49.1+，或设 `COMFYUI_URL` / `config.local.json` |
| `node_errors` / `unknown class_type: YuE2GenerateABC` / `YuE2GenerateMusic` | ComfyUI 版本旧或缺少 YuE 节点；或模型不在 `checkpoints/` | 升级 ComfyUI；确认 `yue2_3b_int8_convrot.safetensors` 位于 `models/checkpoints/` |
| 明明没产物却 `SKIP` | 同名 FLAC 已存在（幂等） | 加 `--force`，或删掉 `outputs/music/s01_seed<seed>.flac` 后重跑 |
| 生成 2 分钟超时 / 显存不足 | 先跑了 04/05 未释放显存 | 重启 ComfyUI 释放显存后再跑 01 |
| 单 seed 生成 36 s 左右正常，但 3 个一起跑变慢 | 正常，串行排队 | 3 seed 约 114 s（36.1+39.1+39.2）；想省时可只抽 `--seed 20262001` |

### 2.3 02 ASR 质检

| 现象 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: faster_whisper` | 当前 Python 没装 faster-whisper，或装在独立目录 | `pip install faster-whisper`；或设 `ASR_PKGS`（默认 `<COMFYUI_DIR>/_tools/_asr_pkgs`）指向已装包目录 |
| 卡住/报错 `Download ... failed` / 连接 HuggingFace 失败 | faster-whisper 试图下载 `small` 模型而网络不可达 | 把模型缓存准备好并设 `ASR_MODEL_ROOT`（如 `<COMFYUI_DIR>/_tools/_asr_model`，目录内含 `model.bin`、`config.json`、`tokenizer.json` 等）；详见 [08 §2.3](08-reproduce-step-by-step.md) |
| `No candidates found in … — run 01_gen_song_yue2.py first.` | `outputs/music/s01_seed*.flac` 不存在 | 跑 01；或把原始候选放到该目录；路线 B 不需要 02（用仓库自带逐词 JSON） |
| 复跑母带的 avg/cov 与 `records/music/asr_summary.json` 不同 | 输入变了（母带已 −1.47 dB，而汇总的 avg 0.716/cov 0.833 是未加增益的原始 FLAC）；ASR 对增益/编码敏感，覆盖率阈值附近的句子会翻转 | 正常；本次实测母带 avg 0.714 / cov 0.722，与原值差异已写入 [03 §3.6](03-music-yue2.md) 与 selftest。**07 字幕永远用 `records/music/asr_s01_seed20262001.json`**，不受 02 重跑影响 |
| 输出没有 `coverage_0.6` 字段 | 字段名分布在两份文件：单候选 `outputs/records/asr_s01_seed<seed>.json` 里有 `coverage_0.6`、`line_hits`、`segments`；汇总 `asr_summary.json` 里叫 `coverage` | 看汇总用 `coverage`；看逐词用 `segments[].words[]`（含 `w/s/e`） |

### 2.4 03 母带

| 现象 | 原因 | 解决 |
|---|---|---|
| 找不到 `s01_seed20262001.flac` | 默认读 `outputs/music/s01_seed20262001.flac`，没跑 01 | 跑 `python reproduce\03_master_song.py --src <原始候选 flac>`，或先用仓库外原始候选；路线 B/D 跳过 03（直接使用仓库自带母带 `assets/audio/song01_final.flac`） |
| 输出增益不是 −1.47 dB | 输入不是原始候选（如输入了已母带化的 FLAC，二次增益会不同） | 用原始 `s01_seed20262001.flac`（−14.53 LUFS / −0.51 dBTP）作为 `--src`，应为 `gain=-1.47 dB`，输出 SHA 与 `5d314dc2…4b034b` 一致 |
| 报 `ffmpeg` 找不到 | 没装在 PATH | 设 `FFMPEG` 环境变量或装 `imageio-ffmpeg`；本次自检用的是 ComfyUI 自带的 ffmpeg 9.0.2 |
| 跑完 03 后 07 的成片 hash 变了 | 07 优先用 `outputs/audio/01_山风跑过的地方.flac`；重跑 03 的 MP3/FLAC 元数据或编码器版本不同会改变字节 | 正常；若要复刻原始字节，用仓库自带 FLAC 或本次自检同版本 ffmpeg。规格检查（09 七项）应仍全 true |

### 2.5 04 关键帧（Qwen-Image 2.1 Base）

| 现象 | 原因 | 解决 |
|---|---|---|
| `COMFYUI_UNREACHABLE` | 同上 | 启动 ComfyUI / 改 `COMFYUI_URL` |
| `node_errors` / `unknown class_type: TextEncodeQwenImage21` 等 | ComfyUI 版本旧（`TextEncodeQwenImage21`、`UNETLoader`、`CLIPLoader(type=qwen_image)` 需 0.49.1 内置节点） | 升级到 0.49.1+；本项目未使用任何自定义节点 |
| `EXEC_FAIL` / `NO_OUTPUT` / `TIMEOUT` | ComfyUI 报错、OOM，或输出没写到预期目录 | 看 ComfyUI 控制台错误；确认输出目录映射；释放显存后重跑单镜 `python reproduce\04_gen_keyframes.py s03` |
| 24 个都 `SKIP` 了但想重抽某几张 | 幂等跳过（已有 `sXX.png` > 200 KB） | `python reproduce\04_gen_keyframes.py s03 s07 --force`（整批 `--force` 也可） |
| 图片尺寸不对/不是 1920×1088 | 工作流 `EmptyLatentImage` 被改 | 对照 [04 §2](04-keyframes-qwen-image.md) 的 8 节点表：1920×1088、25 步、euler simple、cfg 1.0 |
| 想复刻原始 24 张 PNG | 仓库只带 JPG 副本 | PNG 原片 SHA 在 `data/original_outputs.sha256`；同权重同 seed 重跑可得到高度接近的图，但像素不必逐字节一致（见 Q16） |

### 2.6 05 镜头（LTX-2.5 两阶段）

| 现象 | 原因 | 解决 |
|---|---|---|
| `MISSING_KEYFRAME sXX` | `outputs/keyframes/sXX.png` 不存在，或关键帧在别的输出目录 | 先跑 04；确认两条命令在同一个 `SHANFENG_OUTPUTS` 下 |
| `FAIL` / `TIMEOUT` / OOM | 显存不足（17.44 GiB 主干 + 14.32 GiB 文本编码器换入，24 GB 卡余量很小）；或别的程序占用显存 | 关掉占显存应用、重启 ComfyUI；重跑同命令自动 `SKIP` 已完成镜；反复在某一镜 OOM 可单独重跑该镜 |
| `HTTP_FAIL` / `NO_VIDEO_OUTPUT` | ComfyUI 执行失败或 SaveVideo 输出未找到 | 看 ComfyUI 控制台；确认 `COMFYUI_DIR/input/shanfeng_kf_sXX.png` 被写入（盘满/权限？）；重跑该镜 |
| 全部 `SKIP` 了 | 24 段已存在且 >200 KB | `--force` 重跑指定镜或全部 |
| 总耗时比 60 分钟长 | 显卡降频、ComfyUI 首次加载模型、显存换页 | 正常波动；参考耗时：s01 331.3 s、s24 54.4 s、合计 3619.1 s（长度正相关，见 [05 §4](05-video-ltx25.md)） |
| 画面糊/闪烁/结构崩坏 | 本片无人物；纯风景下的 Artifact 通常与提示词过载、首帧未对齐或精修参数错误有关 | 检查 Stage A 960×544 8 步与 Stage B 3 步的 sigmas、`LTXVLatentUpsampler ×2`、`VAEDecodeTiled(512/64/64/16)` 是否按 [05 §3](05-video-ltx25.md) 设置；负向提示词保持 `data/shotlist.json` 的 `shot_negative_prompt` 原值；若单镜失败，重抽该镜（seed 相同仍会得到高度接近的同款结果） |

### 2.7 06 裁切拼接

| 现象 | 原因 | 解决 |
|---|---|---|
| `MISSING` | 某镜 `outputs/shots/sXX.mp4` 不存在 | 补跑该镜（05） |
| `FRAME_COUNT_MISMATCH` / `TOTAL_MISMATCH` | 05 输出帧数 ≠ `gen_len`（文件损坏、重跑用了不同 `gen_len`、或未完全下载/写入） | 看该镜日志；`--force` 重跑该镜（或删掉该镜 MP4 后重跑 05，自动补这一镜） |
| `FFMPEG_FAIL` / `CONCAT_FAIL` | ffmpeg 不在 PATH、磁盘满、concatenation 列表路径转义问题 | 设 `FFMPEG`；确认 `outputs/edit/trim/` 可写且磁盘 ≥ 2 GB；必要时手动检查该镜 `ffprobe` |
| 06 跑得比预期慢 | 24 镜需分别解码/重编码到 `trim/` 再 `-c copy` 拼接 | 参考 34.9 s（Windows、SSD）；磁盘慢或使用机械盘会更久，正常 |

### 2.8 07 字幕合成 + 编码

| 现象 | 原因 | 解决 |
|---|---|---|
| `Missing … base_timeline.mp4` | 没跑 06 / 输出目录不对 | 先 06；路线 D 请把已有 `base_timeline.mp4` 放到 `outputs/edit/` |
| `Missing … simkai.ttf` / 提示设 `SIMKAI_FONT` | 非 Windows 或字体路径不同；仓库不分发字体 | 设置 `SIMKAI_FONT`（中易楷体风格）、`MSYH_FONT`、`MSYHBD_FONT`（雅黑/黑体）；Linux 示例见 [08 §7](08-reproduce-step-by-step.md)。字体不同 → hash 不同但流程仍应通过 |
| `Missing … song01` / 母带 FLAC 找不到 | `outputs/audio/` 与仓库 `assets/audio/song01_final.flac` 都没有 | 跑 03 或把母带放到 `outputs/audio/01_山风跑过的地方.flac`；检查 `SHANFENG_OUTPUTS` 是否指错 |
| 字幕时间轴错位 / 字不亮 | `asr_s01_seed20262001.json` 缺失或被替换成了别的歌的 ASR | 确保 `outputs/records/` 无同名错误文件（有则删除，让它回退到 `records/music/` 的原始文件）；或直接清空 `outputs/records/asr_s01_seed20262001.json` |
| `DECODE_SHORT frame N` | 07 的 python 管道从 ffmpeg 读到的帧不完整（解码器错误/管道死锁），极少数发生在内存或磁盘紧张时 | 看 `outputs/records/final_ffmpeg.log`；关掉占资源程序后重跑；确认 `base_timeline.mp4` 用 `06` 或原始文件（ffprobe 帧数 2675） |
| 编码到一半 `ENCODE_DONE` 不出现 / 磁盘满 | 07 会写约 241 MB 成片 + 管道缓存；若 `outputs/final/` 所在盘 < 500 MB 空间会失败 | 清理磁盘或设 `SHANFENG_OUTPUTS` 到大盘 |
| 07 很慢（> 6 分钟） | CPU 弱、磁盘慢，或使用了 `-preset slow` | 原机 243.1 s（11 fps），本次自检 221.2 s（12.1 fps）；CPU 核少会明显变慢。`-preset slow` 为复刻字节所必需，不建议改 |
| `size` 不是 252892526 | 输入（base/母带/ASR/字体）或 ffmpeg 版本不同 | 见 Q15；只要 09 七项全 true 即合格；要字节一致请按 Q15 条件对齐 |
| Windows 上 `07` 的字体能加载但字形不同 | 用了不同 Windows 版本的 simkai/msyh，或被替换成了别的字体 | 用 `C:\Windows\Fonts\simkai.ttf`、`msyh.ttc`、`msyhbd.ttc` 原版；核对 `config.py` 解析到的字体路径 |

### 2.9 08 质检物料与 09 终检

| 现象 | 原因 | 解决 |
|---|---|---|
| 08 缺字体（生成封面/总览时） | 封面/中文字图需要雅黑粗体 `msyhbd.ttc` | 设 `MSYHBD_FONT`；Windows 默认存在；Linux 用 Noto Sans CJK Bold 替代（输出图片样式略变，不影响成片） |
| 08 很慢/内存高 | 要解码 20 张全分辨率帧 + 拼 24 镜总览 + 计算 ebur128 | 本次自检正常通过；机器内存小可先关其它程序 |
| 09 `ALL_OK` 没出现、打印 `VERIFY_FAILED` 或某项 `false` | 见下：按具体检查项修 | `loudness_near_-16` 不过 → 母带不是 −16.0±0.6 LUFS（换回 `assets/audio/song01_final.flac` 或重做 03）；`frames_exact` 不过 → base 不是 2675 帧（重跑 06）；`true_peak_safe` 不过 → 母带真峰值 > −1.0 dBTP；`size_1920x1080`/`has_aac_audio`/`is_mp4_h264`/`fps_24` 不过 → 用 06 产物做 base 后重跑 07 |
| 09 报 `VERIFY_FAILED: … no such file` | 没跑 07/08，或 `SHANFENG_OUTPUTS` 指错 | 先 07 → 08 → 09；确认 `outputs/final/山风跑过的地方_MV_1080p.mp4` 存在 |
| 09 的 `matches_reference_sha256: false` | 不是错误：字体/ffmpeg/母带/base 有任一不同就会 false | 看 7 项 checks 是否全 true；要字节复现见 Q15 |

---

## 3. 平台差异（Windows / Linux / macOS）

| 项 | Windows（参考机） | Linux | macOS |
|---|---|---|---|
| Bash/PowerShell 命令 | `python reproduce\01_…py` 或 `.\reproduce\run_all.ps1` | `python3 reproduce/01_…py` 或 `./reproduce/run_all.sh` | 同 Linux；Apple Silicon 无 CUDA，**不能跑 ComfyUI 的 CUDA 工作流（01/04/05）**，但可跑路线 D 的 07→09（字体需替换） |
| 字体 | `C:\Windows\Fonts\simkai.ttf`、`msyh.ttc`、`msyhbd.ttc` | 装楷体风格+Noto CJK，设 `SIMKAI_FONT` 等 | 装楷体/苹方等，设三个字体环境变量；hash 必不同 |
| ffmpeg | ComfyUI 自带 9.0.2 或 PATH | `apt install ffmpeg` 或 `pip install imageio-ffmpeg` | `brew install ffmpeg` 或 imageio-ffmpeg |
| ComfyUI 路径 | `C:\comfyui`（默认） | `COMFYUI_DIR=/path/to/ComfyUI`；`COMFYUI_URL` 同 | 不适用（不建议） |
| 权重目录 | `C:\comfyui-models` 或 `COMFYUI_DIR/models/` | 同上，或在 `COMFYUI_DIR/models/` 建软链 | — |
| 显存/GPU | RTX 5090 Laptop 24 GB 已验证 | 需支持 NVFP4 的 NVIDIA 卡 + 对应 PyTorch；**未验证** | — |
| 路径大小写 | 不敏感 | 敏感（脚本全用 `pathlib` 与正斜杠） | 默认不敏感 |

---

## 4. 时间与资源预期

| 步骤 | 参考机耗时（RTX 5090 Laptop 24 GB / 32 GB RAM） | 备注 |
|---|---:|---|
| 00 预检 | 数秒 | 只看依赖与权重哈希 |
| 01 歌曲 | 36.1 s / seed；3 seed ≈ 114 s | ComfyUI + YuE2-3B |
| 02 ASR | 分钟级（CPU） | faster-whisper small；单候选约 1–2 分钟量级，视 CPU 而定 |
| 03 母带 | 秒级 | 线性增益 + 重采样封装 |
| 04 关键帧 | 32.1–36.4 s/张，合计 **800.5 s（13.3 min）** | Qwen-Image 2.1 Base 25 步 |
| 05 LTX 镜头 | 54.4–331.3 s/镜，合计 **3619.1 s（60.3 min）** | 两阶段 960×544→1920×1088；随 `gen_len` 增长 |
| 06 裁切拼接 | 34.9 s（原机） | 24 镜转码 + concat |
| 07 字幕合成+编码 | 243.1 s（原机）/ 221.2 s（2026-12-27 自检） | ≈ 11–12 fps 逐帧渲染 |
| 08 质检物料 | 数十秒（本次自检未单独计时） | 20 帧 + 总览 + 6 帧字幕 + ebur128 |
| 09 终检 | 数秒 | 7 项 + SHA |
| **路线 B（04→09）** | **≈ 78 分钟** | 04 13.3 + 05 60.3 + 06 0.6 + 07 4 ≈ 78.2 min |
| **路线 C（01→09）** | **≈ 80–83 分钟** | 再加 01/02/03（单抽 36 s 或 3 抽 114 s + ASR 分钟级 + 03 秒级） |
| **路线 D（07→09）** | **4–5 分钟** | 不需要 GPU/ComfyUI |

> 另需磁盘：`outputs/` 全流程产物（24 PNG ≈ 数十 MB、24 段镜头 ≈ 数百 MB 到 1 GB+、base/成片 ≈ 0.3–0.5 GB、QA 抽帧 ≈ 数十 MB），建议预留 **≥ 5 GB** 空闲。原始 24 段镜头与 1080p 成片不在仓库内。

---

## 5. 仍然解决不了？

1. 先确认 `00_preflight.py` 全绿、且你看的是本仓库 `reproduce/` 下的脚本（不是原始项目 `脚本/`）；
2. 对照 [07 §6](07-assembly-and-qc.md) 的自检记录，确认你的输出属于“路线 D 已实测”还是“路线 B/C 需自跑”；
3. 在 GitHub 提 issue 时请附：`00` 的完整输出、出错步骤命令、`outputs/records/` 对应日志最后 30 行、GPU 型号/驱动、ComfyUI 版本、操作系统。这样能最快定位是环境差、权重差还是参数改错。