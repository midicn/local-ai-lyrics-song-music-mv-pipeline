# 08 · 从零复现：环境、模型、每一步命令与预期结果

> 这页是“照做就能跑”的手册。先选你的复现路线（§1），按 §2–§4 装环境/放模型/配路径，然后从 §5 的 00→09 逐条执行。
> 已在本机验证的路径都会标 **[已实测]**；依赖 ComfyUI 推理、本次打包时未重跑的步骤会标 **[原项目实测]**（参数、seed、日志均来自 2026-12-17 的真实运行）。

---

## 1. 选择复现路线

| 路线 | 你要做什么 | 需要 | 预计耗时 | 产出 |
|---|---|---|---|---|
| **A · 只看** | 打开仓库里的预览/图片/音频，不用装任何东西 | 无 | 0 | 看/听结果 |
| **B · 复用歌曲，复现画面**（推荐给想动手的人） | 仓库已带**母带 FLAC** 与 **ASR 逐词时间戳**；从 `00 → 04 → 05 → 06 → 07 → 08 → 09` | NVIDIA GPU（24 GB 级，已验证 RTX 5090 Laptop）+ ComfyUI 0.49.1 + 7 个画面权重 | ≈ 78 分钟（04 13.3 min + 05 60.3 min + 06 35 s + 07 4 min） | 1080p 成片 + 质检物料 |
| **C · 从零全流程** | 再加 YuE2-3B 权重，`00 → 01 → 02 → 03 → 04 → … → 09` 全跑 | 上面全部 + `yue2_3b_int8_convrot.safetensors`（3.69 GiB） | ≈ 80 分钟（01 用 `--seed 20262001` 单抽 36 s；3 seed 全抽约 114 s；02 ASR 分钟级；03 秒级） | 从歌词到成片的完整重建 |
| **D · 离线重渲染 / 验证** | 你已有 `base_timeline.mp4`（来自 05+06 或原项目）：只跑 `07 → 08 → 09`；或只跑 `09` 验一个已有成片 | 无需 GPU、无需 ComfyUI；只要 ffmpeg + Pillow + NumPy + 楷体/雅黑 | 07 约 4 分钟；09 数秒 | 与原始逐字节相同的成片（见 [07 §6](07-assembly-and-qc.md)） |

> 怎么选？只想“看怎么做的”→ A + 读 [01](01-overview.md)–[07](07-assembly-and-qc.md)；想做同款 MV → B（最省时间，跳过歌曲抽卡）；想改歌词/换歌/研究 YuE2 → C。

---

## 2. 硬件与软件环境

### 2.1 参考机器（所有耗时数字的来源）

| 项目 | 配置 |
|---|---|
| GPU | **NVIDIA GeForce RTX 5090 Laptop GPU，24 GB VRAM** |
| 内存 | 32 GB RAM |
| 系统 | Windows（PowerShell 7）；全流程离线运行 |
| ComfyUI | **0.49.1**（内置 `comfy_extras/nodes_yue2.py`、Qwen-Image / LTX 节点；`custom_nodes/` 里装了 ComfyUI-LTXVideo、ComfyUI-GGUF、ComfyUI-Manager，但本流程**未依赖**，30 节点 LTX 工作流全部是内置节点） |
| Python（跑 ComfyUI / 生成步骤） | 3.13.14（ComfyUI venv） |
| Python 包（脚本） | Pillow 13.0.0、NumPy 2.5.5；`02` 另需 `faster-whisper`（small 模型，CPU int8） |
| PyTorch | 2.15.0+cu132 |
| ffmpeg | 9.0.2（imageio-ffmpeg 自带 `ffmpeg-win-x86_64-v9.0.2.exe`；用系统 PATH 里的 ffmpeg 也可以） |
| 磁盘 | 建议 ≥ 25 GiB 空闲（不含模型权重；24 张 PNG + 24 段镜头 + 中间片约几 GB） |

> **GPU 说明**：`01/04/05` 需要 ComfyUI 的 GPU 推理（LTX-2.5 权重是 **NVFP4**，本项目只在 RTX 5090 Laptop 24 GB 上验证过；其他显卡请自行确认 NVFP4 支持与显存）。`02/03/06/07/08/09` 只吃 CPU（07 是 Pillow + x264，纯 CPU）。
> **全流程离线**：生成阶段连 `127.0.0.1:8188` 本机 ComfyUI；只有 `02` 首次运行 faster-whisper 时，如果 `ASR_MODEL_ROOT` 没有缓存，会联网下载 small 模型（约几百 MB；可提前用 `python 02_check_song_asr.py` 自动下，或把已缓存的 `_asr_model` 目录指给 `ASR_MODEL_ROOT`）。

### 2.2 一步步装环境

```powershell
# 1) 仓库放到任意目录（路径不要带单引号；其余中文/空格均可）
cd path\to\local-ai-lyrics-song-music-mv-pipeline\songs\01-shanfeng-mv

# 2) Python 依赖（≥3.10；核心只要 Pillow+NumPy，02 要 faster-whisper）
python -m pip install -r reproduce\requirements.txt

# 3) ffmpeg：二选一
#    a. 系统已装 ffmpeg 且在 PATH（Windows 可 winget install Gyan.FFmpeg）
#    b. 不装：pip 装上 imageio-ffmpeg 后脚本会自动找到自带二进制（config.py 的候选项已覆盖）
#    或显式指定： $env:FFMPEG = "D:\tools\ffmpeg\bin\ffmpeg.exe"

# 4) ComfyUI 0.49.1（仅路线 B/C 需要）：按官方方式装好并启动，确认 http://127.0.0.1:8188 可访问
#    如果 ComfyUI 不在 C:\comfyui，稍后设 COMFYUI_DIR

# 5) 字体（仅路线 B/C/D 的字幕步骤 07/08 需要）
#    Windows 默认即有 C:\Windows\Fonts\simkai.ttf（楷体）与 msyh.ttc / msyhbd.ttc（微软雅黑），开箱即用
```

### 2.3 Python 依赖与可选环境变量

`reproduce/requirements.txt`：

```text
Pillow>=10.0
numpy>=1.26
faster-whisper>=1.0   # 仅 02 需要；首次会下载 small 模型
```

`reproduce/config.py` 的配置优先级：**环境变量 > `reproduce/config.local.json` > 内置默认值**。可配置项：

| 环境变量 | `config.local.json` 键 | 默认值 | 说明 |
|---|---|---|---|
| `SHANFENG_OUTPUTS` | `outputs_dir` | `<repo>/outputs` | 所有生成产物的根目录（可指到仓库外） |
| `COMFYUI_URL` | `comfyui_url` | `http://127.0.0.1:8188` | ComfyUI HTTP API 地址 |
| `COMFYUI_DIR` | `comfyui_dir` | `C:\comfyui` | ComfyUI 安装目录；05 会把关键帧拷到 `<COMFYUI_DIR>/input/`，并从 `<COMFYUI_DIR>/output/` 取生成文件；02 也会尝试 `<COMFYUI_DIR>/_tools/_asr_pkgs` |
| `FFMPEG` | `ffmpeg` | 自动探测（PATH → imageio-ffmpeg → 常见路径） | ffmpeg 可执行文件 |
| `SIMKAI_FONT` | `simkai_font` | `C:\Windows\Fonts\simkai.ttf`（非 Windows 自动回退到 ukai/Noto Serif CJK/Songti 等候选） | 歌词/片头/片尾主字体（楷体风格） |
| `MSYH_FONT` | `msyh_font` | `C:\Windows\Fonts\msyh.ttc`（回退 Noto Sans CJK / wqy / PingFang） | 小字标签/署名/总览图字体 |
| `MSYHBD_FONT` | `msyhbd_font` | `C:\Windows\Fonts\msyhbd.ttc`（回退 Noto Sans CJK Bold 等） | 加粗小字（`08` 拼图标题） |
| `ASR_MODEL_ROOT` | `asr_model_root` | `<repo>/models/asr`（或本机的 `C:\comfyui\_tools\_asr_model`） | faster-whisper small 模型缓存/下载目录 |
| `ASR_PKGS` | —（只读环境变量） | `<COMFYUI_DIR>/_tools/_asr_pkgs` | 若 faster-whisper 没装进当前 venv、而在某个独立包目录，脚本会把它加进 `sys.path` |

**不想用环境变量？**复制 `reproduce/config.example.json` 为 `reproduce/config.local.json`（已在 `.gitignore` 里，不会被提交），填写路径即可：

```json
{
  "outputs_dir": "",
  "comfyui_url": "http://127.0.0.1:8188",
  "comfyui_dir": "C:\\comfyui",
  "ffmpeg": "",
  "simkai_font": "",
  "msyh_font": "",
  "msyhbd_font": "",
  "asr_model_root": ""
}
```

> PowerShell 临时设置示例：`$env:COMFYUI_DIR = "D:\AI\ComfyUI"; $env:SHANFENG_OUTPUTS = "D:\mv_out"`（只对当前终端会话生效；写进 `config.local.json` 可以固定下来）。

---

## 3. 9 个模型权重：放哪里、叫什么、怎么校验

所有数字来自 `data/model_manifest.json`（文件大小精确到字节、SHA-256 为实际文件校验值）。目录按 ComfyUI 默认模型根（如 `C:\comfyui-models`，通过 `extra_model_paths.yaml` 映射，或直接放进 `ComfyUI/models/`）：

| # | 模型 | 文件名 | ComfyUI 子目录 | 大小 (GiB) | 用在 | 许可提示 |
|---:|---|---|---|---:|---|---|
| 1 | YuE2-3B INT8 | `yue2_3b_int8_convrot.safetensors` | `models/checkpoints` | 3.69 | 01 歌曲 | CC BY-NC 4.0 + Individual Creator Permission（个人输出可商用，公司需授权） |
| 2 | Qwen-Image 2.1 Base INT8 | `qwen_image_2.1_int8_convrot.safetensors` | `models/diffusion_models` | 6.76 | 04 关键帧 | Qwen Research License（仅研究/评估，🔴 不可商用） |
| 3 | Qwen3-VL 8B INT8 | `qwen3vl_8b_int8_convrot.safetensors` | `models/text_encoders` | 8.71 | 04 文本编码器（`type=qwen_image`） | 上游 Apache-2.0；打包仓另有 LICENSE 以打包仓为准 |
| 4 | Qwen-Image 2.1 VAE BF16 | `qwen_image_2.1_vae_bf16.safetensors` | `models/vae` | 0.63 | 04 VAE | Qwen Research License（随主模型） |
| 5 | LTX-2.5 22B distilled NVFP4 | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors` | `models/diffusion_models` | 17.44 | 05 视频 | LTX-2.x Community License（年营收 < 1000 万美元可免费商用，有条件） |
| 6 | Gemma 4 12B（LTX 编码器） | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` | `models/text_encoders` | 14.32 | 05 文本编码器（`type=ltxv`） | Gemma 4 基座 Apache-2.0；LTX 打包投影部分按 LTX 条件 |
| 7 | LTX-2.5 Video VAE BF16 | `ltx-2.5-video-vae-bf16.safetensors` | `models/vae` | 1.37 | 05 视频 VAE（`VAEDecodeTiled`） | LTX-2.x Community License |
| 8 | LTX-2.5 Audio VAE BF16 | `ltx-2.5-audio-vae-bf16.safetensors` | `models/vae` | 0.34 | 05 音频分支（环境声，成片不用） | LTX-2.x Community License（未进成片） |
| 9 | LTX-2.5 Latent Spatial Upscaler ×2 | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | `models/latent_upscale_models` | 0.93 | 05 潜空间 ×2（960×544→1920×1088） | LTX-2.x Community License |

> **许可提示（2026-12-27 复核）**：这 9 个权重不随仓库分发。若要商用，请先读 [`docs/13-license-inventory.md`](13-license-inventory.md)：Qwen-Image 2.1 / VAE 仅研究评估，LTX 有条件，YuE2 对个人与公司不同；不要直接把本片当商用素材。

**SHA-256 对照（完整值，`data/model_manifest.json`）**：

```text
# 1  yue2_3b_int8_convrot.safetensors
96fe199377309001ed8cd26a944baeee8cc31a20ba7c36d1d3c0a7e1f4149db6
# 2  qwen_image_2.1_int8_convrot.safetensors
cb74113cb03faecd79611b01fd7fd642f0aa60d6f0b95086abee214d75eaa57d
# 3  qwen3vl_8b_int8_convrot.safetensors
8bfd0f6e12abf2d2d697ecc888e5e90b0d6741d6708f05799f53afa560452e8f
# 4  qwen_image_2.1_vae_bf16.safetensors
bb21f7473051e1ac368515dd3f2e15cd44d7a11748ee8823e1ddca3e4876b7c9
# 5  ltx-2.5-22b-distilled-transformer-nvfp4.safetensors
4b94231e734c1950f8f6826cb8bd8715d94be5b3e04f8256ee060c5bc3886c30
# 6  gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors
6ce688a0aa98a5fa36a9f1e6c3f42152a498cc2b53ee8c15674c64244f91487f
# 7  ltx-2.5-video-vae-bf16.safetensors
847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3
# 8  ltx-2.5-audio-vae-bf16.safetensors
c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5
# 9  ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors
eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8
```

**校验命令**：

```powershell
# PowerShell 逐文件算哈希（把路径换成你的模型根目录）
Get-ChildItem -Recurse -File "C:\comfyui-models" -Include *.safetensors |
  ForEach-Object { "{0}  {1}" -f (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower(), $_.Name }
```

```bash
# Linux / macOS
find /path/to/models -name '*.safetensors' -exec sha256sum {} \;
```

> `00_preflight.py` 会在 `COMFYUI_DIR`、`C:\comfyui-models`、`<repo>/models` 三处按上表子目录找权重并打 `OK/MISS`（只 warning；若你的模型根目录在别处，把这 9 个文件放对位置或做软链，或忽略该节以 ComfyUI 实际加载为准）。
> `03/07/08/09` 需要的仓库内 `assets/audio/song01_final.flac`、`records/music/asr_s01_seed20262001.json` 已随仓库分发，**不需要**下载模型即可跑通路线 D 的 07→09（只要你已有 `base_timeline.mp4`）。

---

## 4. 配置自检：`00_preflight.py`

```powershell
python reproduce\00_preflight.py
```

**预期看到**（节选）：

```text
REPO_ROOT   : <repo>
OUTPUTS     : <repo>\outputs
COMFYUI_URL : http://127.0.0.1:8188
COMFYUI_DIR : C:\comfyui
FFMPEG      : ...ffmpeg...
SIMKAI      : C:\Windows\Fonts\simkai.ttf
MSYH/MSYHB  : C:\Windows\Fonts\msyh.ttc / C:\Windows\Fonts\msyhbd.ttc
SONG_FLAC   : <repo>\assets\audio\song01_final.flac
ASR_JSON    : <repo>\records\music\asr_s01_seed20262001.json
[Python] 3.13.x
  OK  PIL ...
  OK  numpy ...
[ffmpeg] OK  ffmpeg version ...
[fonts]
  OK   SIMKAI (楷体): ...
  OK   MSYH (微软雅黑): ...
  OK   MSYHBD (粗体): ...
[repo assets] ... 5 个 OK
[disk] free ... GiB ...
[model weights] (warning only ...)
  OK   Qwen-Image 2.1 Base ...
  ... (9 个 OK)
[ComfyUI] OK  http://127.0.0.1:8188 ...   # 没开 ComfyUI 则是 WARN（跑 01/04/05 前必须 OK）
RESULT: READY (warnings possible)
```

- 退出码 0 = 核心依赖/字体/仓库资产齐全；1 = 有 `FAIL`（按提示修 Python/Pillow/NumPy/ffmpeg/字体）。
- 本次打包自检时 ComfyUI 8188 未启动，`00` 仅 `WARN`，最终仍输出 `READY`，9 个权重全部 `OK`（[records/verification/selftest_20261227.json](../records/verification/selftest_20261227.json)）。

---

## 5. 逐步执行（00 → 09）

> 所有命令在**仓库根目录**执行。`outputs/` 默认在仓库内（`SHANFENG_OUTPUTS` 可改）；每步都幂等/可重入（01/04/05 已有产物会 `SKIP`，`--force` 重跑；06–09 覆盖写）。
> 也可以用封装 runner：`.\reproduce\run_all.ps1 -Steps "04,05,06,07,08,09"`（Windows）或 `./reproduce/run_all.sh 04 05 06 07 08 09`（Linux/macOS）。

### Step 00 · 预检（数秒，已实测）
见 §4。输出 `READY`。

### Step 01 · YuE2-3B 生成歌曲候选（[原项目实测]，36.1 s/seed）— 路线 C

```powershell
# 只重抽最终选定的那一首（推荐；36 s）
python reproduce\01_gen_song_yue2.py --seed 20262001
# 或一次抽全部 3 个候选（约 114 s：36.1 + 39.1 + 39.2）
python reproduce\01_gen_song_yue2.py
```

- **输入**：`data/song01.json`（`style_prompt`、`lyrics_block`、`requested_max_seconds`、3 个 `seed`）。
- **前置**：ComfyUI 运行中；`yue2_3b_int8_convrot.safetensors` 在 `checkpoints/`；ComfyUI 0.49.1（`YuE2GenerateABC`/`YuE2GenerateMusic` 节点存在）。
- **输出**：`outputs/music/s01_seed<seed>.flac`（原始 48 kHz 立体声）、`outputs/music/s01_seed<seed>_preview.mp3`（loudnorm 320k 试听）、`outputs/records/s01_seed<seed>.abc.txt`（ABC 谱）、`outputs/records/song_records.json`。
- **成功标志**：日志 `== OK s01_seed20262001 36.1s -> ...`。
- 详见 [03 · 歌曲](03-music-yue2.md)。

### Step 02 · ASR 质检 + 逐词时间戳（[已实测] CPU 分钟级）— 路线 C

```powershell
python reproduce\02_check_song_asr.py                 # 检查 outputs/music/ 下所有 s01_seed*.flac
python reproduce\02_check_song_asr.py 20262001        # 只检一个 seed
# 若 faster-whisper 在独立目录而不是当前 venv：
#   $env:ASR_PKGS = "C:\comfyui\_tools\_asr_pkgs"
# 若模型缓存不在默认位置：
#   $env:ASR_MODEL_ROOT = "C:\comfyui\_tools\_asr_model"
```

- **输出**：
  - `outputs/records/asr_s01_seed<seed>.json` — 逐词时间戳（`segments[].words[]`，含 `w/s/e`，07 字幕直接消费）＋ 该候选指标（`coverage_0.6`、`avg_ratio`、`first_word`、`last_word`、`line_hits`、`audio` 复测）；
  - `outputs/records/asr_summary.json` — 每候选一行：`avg_ratio`、`coverage`（逐句阈值 0.6 的覆盖率）、`first_word`、`last_word`、`lufs`、`tp`、`line_ratios`、`file_sec`。
- **成功标志**：日志打印 `s01_seed20262001 avg=0.716 cov=0.833 ...`；对 3 个 seed 排序后 20262001 仍是第一名（详见 [03 §3.2](03-music-yue2.md)）。
- 本次自检用母带（已 −1.47 dB）复跑得 avg 0.714 / cov 0.722 / −16.0 LUFS / −1.98 dBTP；**只要 07 字幕使用的是仓库自带的 `records/music/asr_s01_seed20262001.json`，复刻成片不受影响**。

### Step 03 · 母带：线性增益 −1.47 dB（[已实测] 秒级）— 路线 C（或已有原始 FLAC 时）

```powershell
python reproduce\03_master_song.py
# 默认读 outputs/music/s01_seed20262001.flac；也可指定：
python reproduce\03_master_song.py --src <path\to\s01_seed20262001.flac>
```

- **输出**：`outputs/audio/01_山风跑过的地方.flac`（48 kHz/16-bit 立体声，−16.00 LUFS / −1.98 dBTP，含 ID3 标签，10.33 MB）、`outputs/audio/01_山风跑过的地方.mp3`（320 kbps）、`outputs/records/mastering.json`。
- **成功标志**：日志打印 `gain=-1.47 dB` 与成稿复测值；本次自检输出 FLAC 与 `assets/audio/song01_final.flac` 的 SHA-256 完全一致：`5d314dc264a9602a2e3fcd0c3f0389b2509678a484cdb4f5b690ffcbce4b034b`。
- ⚠️ 注意：07 读取母带的顺序是 `outputs/audio/01_山风跑过的地方.flac` 优先于仓库自带 `assets/audio/song01_final.flac`；跑了 03 后会自动用你刚生成的母带。

### Step 04 · Qwen-Image 2.1 Base 生成 24 张关键帧（[原项目实测] 800.5 s ≈ 13.3 min）— 路线 B/C

```powershell
python reproduce\04_gen_keyframes.py             # 全部 24 张；已有 outputs/keyframes/sXX.png 且 >200KB 会 SKIP
python reproduce\04_gen_keyframes.py s03 s07     # 只重抽指定镜头
python reproduce\04_gen_keyframes.py --force     # 全部强制重抽（覆盖）
```

- **前置**：ComfyUI 运行中；Qwen 三件套权重就位；`outputs/keyframes/` 可写。若刚跑完 01，建议重启 ComfyUI 或让它自动换出 YuE2 显存。
- **输出**：`outputs/keyframes/s01.png … s24.png`（1920×1088 PNG）、`outputs/records/kf_log.jsonl`（每行：shot、seed、耗时、prompt、negative_prompt）。
- **成功标志**：24 行 `== OK sXX 3x.xs -> ...`；日志里 seed 依次为 202618200…202618223。
- **时间预期**：32.1–36.4 s/张，合计 800.5 s。详见 [04 · 关键帧](04-keyframes-qwen-image.md)。

### Step 05 · LTX-2.5 两阶段生成 24 段镜头（[原项目实测] 3619.1 s ≈ 60.3 min）— 路线 B/C

```powershell
python reproduce\05_gen_shots.py               # 全部 24 镜；已有 outputs/shots/sXX.mp4 >200KB 会 SKIP（断点续跑）
python reproduce\05_gen_shots.py s01 s24       # 只重生成指定镜
python reproduce\05_gen_shots.py --force       # 全部重跑（覆盖）
```

- **前置**：`outputs/keyframes/s01.png … s24.png` 已存在（否则打印 `MISSING_KEYFRAME`）；ComfyUI 运行中；LTX 6 个权重（5/6/7/8/9 号 + Gemma）就位；脚本会把 `sXX.png` 复制为 `<COMFYUI_DIR>/input/shanfeng_kf_sXX.png`。
- **输出**：`outputs/shots/s01.mp4 … s24.mp4`（1920×1088、24 fps、`gen_len` 帧，带 LTX 生成的环境声音轨）、`outputs/records/shots_log.jsonl`（shot、seed、length、target_frames、seconds、prompt）。
- **成功标志**：每镜 `DONE sXX success <秒>s`；24 镜合计约 60 分钟；最短 s24（54.4 s）、最长 s01（331.3 s）。
- **显存**：24 GB 刚好（NVFP4 主权重 17.44 GiB + Gemma 14.32 GiB 换入 + VAE），跑的时候不要再开占显存的程序。详见 [05 · 镜头](05-video-ltx25.md)。

### Step 06 · 裁切到 1920×1080 + 精确截帧 + 拼接（[原项目实测] 34.9 s）

```powershell
python reproduce\06_build_base.py
```

- **输入**：`outputs/shots/s01.mp4 … s24.mp4`。
- **输出**：`outputs/edit/trim/sXX.mp4`（24 个中间片，video-only，libx264 fast crf13）、`outputs/edit/base_timeline.mp4`（2675 帧、1920×1080、24 fps、无音轨）、`outputs/records/base_timeline.json`。
- **成功标志**：24 行 `TRIM sXX ... frames=N/N OK`，最后 `BASE_DONE frames=2675/2675 ...`；任何镜帧数不符会打印 `FRAME_COUNT_MISMATCH` 并退出 1（回去查 05 输出是否损坏或 `--force` 重跑该镜）。

### Step 07 · 逐帧叠加字幕/片头片尾 + 混母带 + 编码成片（[已实测] 221–243 s）

```powershell
python reproduce\07_composite_final.py
```

- **前置**：`outputs/edit/base_timeline.mp4`；母带 FLAC（§2.3 解析顺序）；ASR 逐词 JSON；字体 `SIMKAI`（以及 08 用的雅黑）。
- **输出**：`outputs/final/山风跑过的地方_MV_1080p.mp4`、`outputs/records/final_render.json`、`final_ffmpeg.log`。
- **成功标志**：日志从 `[1/2675] ...` 到 `[2675/2675] ...`，最后 `ENCODE_DONE rc=0 dec_rc=0 elapsed=... size=252892526`；**若输入与原始成片一致（同 base_timeline + 同母带 + 同 ASR 时间戳 + Windows 原版字体 + 相同 ffmpeg 版本），输出大小与 SHA-256 应与下表一致**。
- 本次 2026-12-27 自检以原 `base_timeline` 重跑 07：**221.2 s**、`size=252892526`、`SHA-256=10d5ca20…46a8f8` 与原始成片逐字节相同（[07 §6](07-assembly-and-qc.md)）。换 ffmpeg 版本/字体时视频字节可能变化，但 09 的规格检查仍应全部通过。

### Step 08 · 抽帧质检物料与预览图（[原项目实测]，本次自检复跑通过）

```powershell
python reproduce\08_make_deliverables.py
```

- **输出**：`outputs/qa/final_t*.jpg`（20 张全分辨率 QA 帧）、`outputs/final/封面_山风跑过的地方.jpg`、`成片预览_字幕节点.jpg`、`分镜总览_24镜.jpg`、`字幕样式预览_6帧.jpg`、`outputs/records/final_verify.json`。
- **成功标志**：最后一行 `DONE {"size_bytes": 252892526, "frames": 2675, "integrated_lufs": -16.0, "true_peak_dbtp": -1.9, "sha256": "10d5ca..."}`。

### Step 09 · 独立终检（[已实测] 数秒）

```powershell
python reproduce\09_verify_final.py
```

- **输出**：`outputs/records/final_check.json`。
- **成功标志**：7 项检查全部 `true`，打印 `ALL_OK`，退出码 0；若与原始成片字节一致还会出现 `"matches_reference_sha256": true`。
- 只验证已有成片时：把该 MP4 放到 `outputs/final/山风跑过的地方_MV_1080p.mp4`（或设 `SHANFENG_OUTPUTS` 让 `FINAL_DIR` 指向它），单独运行本步即可。

---

## 6. 预期产物与对照检查表（路线 C 全跑完后）

| 路径（相对 `outputs/` 或仓库） | 预期值 | 核对方式 |
|---|---|---|
| `music/s01_seed20262001.flac` | 111.44 s，−14.53 LUFS / −0.51 dBTP（原始） | 01 日志 + 02 汇总 |
| `records/asr_s01_seed20262001.json`（或仓库 `records/music/` 同名） | 18 句逐词时间戳 | 打开 JSON 有 `segments[].words[]` |
| `audio/01_山风跑过的地方.flac`（或仓库 `assets/audio/song01_final.flac`） | 10.33 MB，−16.00 LUFS / −1.98 dBTP / LRA 6.8，SHA-256 `5d314dc2…4b034b` | `Get-FileHash` |
| `keyframes/s01.png … s24.png` | 24 张 1920×1088 | `kf_log.jsonl` 24 行 `ok`（原项目） |
| `shots/s01.mp4 … s24.mp4` | 24 段 1920×1088，帧数 `gen_len` 合计 2760 | `shots_log.jsonl` 24 行（原项目） |
| `edit/base_timeline.mp4` | 2675 帧、1920×1080、24 fps、无音轨 | `base_timeline.json` + 打印 |
| `final/山风跑过的地方_MV_1080p.mp4` | **252,892,526 字节**；1920×1080；2675 帧；−16.0 LUFS；−1.9 dBTP；SHA-256 `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8`（原始/本次自检一致） | `final_verify.json` + 09 |
| `records/final_check.json` | `all_ok: true`，`matches_reference_sha256: true`（前提：相同 base/母带/ASR/字体/编码器） | 09 输出 `ALL_OK` |

> 若你只跑了路线 B（复用母带，跳过 01–03）：`01` 的原始 FLAC 不存在，但 07 会自动用仓库内 `assets/audio/song01_final.flac`；02 的 `outputs/records/asr_...json` 不存在时 07 自动用仓库内 `records/music/asr_s01_seed20262001.json`。不需要额外拷贝。

---

## 7. Linux / macOS 复现注意

| 主题 | 做法 |
|---|---|
| Python 依赖 | `python3 -m pip install -r reproduce/requirements.txt`；系统需装 `ffmpeg`（或 `pip install imageio-ffmpeg`，`config.py` 的候选表含 `/usr/bin/ffmpeg`、`/usr/local/bin/ffmpeg`） |
| 运行 ComfyUI | 在 Linux 上按官方方式启动 0.49.1（需 CUDA GPU；NVFP4 的 LTX 权重需要支持 NVFP4 的显卡/框架，本项目只在 RTX 5090 Laptop 上验证过）。`export COMFYUI_DIR=/path/to/ComfyUI COMFYUI_URL=http://127.0.0.1:8188` |
| 权重目录 | Linux 的 `00_preflight.py` 权重检查候选是 `COMFYUI_DIR`、`C:\comfyui-models`、`<repo>/models`；若权重在别处，在 `COMFYUI_DIR/models/` 下建软链或在 `<repo>/models/` 建软链即可让 `00` 也显示 OK（该节只是 warning） |
| **字体（关键）** | Windows 字体不可分发；Linux 上安装楷体风格字体（如 `fonts-arphic-ukai` → `/usr/share/fonts/truetype/arphic/ukai.ttc`）与 Noto Sans CJK；`config.py` 会自动回退到候选列表，也可显式 `export SIMKAI_FONT=/path/to/ukai.ttc MSYH_FONT=/path/to/NotoSansCJK-Regular.ttc MSYHBD_FONT=/path/to/NotoSansCJK-Bold.ttc`。**字体不同 → 字形像素不同 → 成片 SHA-256 必然与原始不同**，但流程、字幕、时长、响度应全部通过 09（`matches_reference_sha256` 会是 `false`，其余 7 项应全 `true`） |
| ASR 依赖 | `pip install faster-whisper` 后直接跑 02；或沿用作者的独立包目录并 `export ASR_PKGS=/path/to/_asr_pkgs`；模型缓存用 `ASR_MODEL_ROOT=/path/to/_asr_model` |
| 路径 | 全脚本用 `pathlib` 拼接路径；06 的 concat 列表会做正斜杠与单引号转义；05 会把关键帧复制到 `COMFYUI_DIR/input/`（Linux 大小写敏感，`ComfyUI/input` 必须存在，ComfyUI 默认已建） |
| GPU 显存 | 与 Windows 相同机型最稳；小于 24 GB 的卡需要自行降规格（例如 05 改小 `gen_len`/分辨率、04 换 Turbo），不属于本仓库已验证范围，请先在 [11 · FAQ](11-faq-troubleshooting.md) 对照再改 |

---

## 8. 常见报错速查（完整版见 [11 · FAQ 与故障排查](11-faq-troubleshooting.md)）

| 现象 | 原因 | 解决 |
|---|---|---|
| `COMFYUI_UNREACHABLE http://127.0.0.1:8188` | ComfyUI 没启动/端口不同 | 启动 ComfyUI；或设 `COMFYUI_URL` / `config.local.json` |
| `node_errors` / `unknown class_type`（YuE2GenerateABC / TextEncodeQwenImage21 / LTXVImgToVideo…） | ComfyUI 版本过旧或节点被插件覆盖 | 升级 ComfyUI 到 0.49.1 或更高；确认内置节点未禁用 |
| 05 中途 `FAIL` / `TIMEOUT` / OOM | 显存被别的程序占用 / 帧数过长 | 关闭占显存应用、重启 ComfyUI 释放；直接重跑同命令，已完成的镜会 `SKIP` 续跑 |
| `MISSING_KEYFRAME sXX` | 没跑 04 或关键帧没在 `outputs/keyframes/` | 先 `python reproduce/04_gen_keyframes.py`（或检查 `SHANFENG_OUTPUTS` 是否两组命令用了不同目录） |
| 04/05 一直 `SKIP` 但想重抽 | 已有产物 >200KB 触发幂等跳过 | 加 `--force`（或删掉对应的 `outputs/keyframes/sXX.png` / `outputs/shots/sXX.mp4`） |
| `Missing ... simkai.ttf` / `set SIMKAI_FONT` | 非 Windows 或字体路径不同 | 设 `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT`（§2.3） |
| 02 `ModuleNotFoundError: faster_whisper` | 当前 venv 没装，或 faster-whisper 在独立目录 | `pip install faster-whisper`；或设 `ASR_PKGS` 指向已装包目录（如 `<COMFYUI_DIR>/_tools/_asr_pkgs`） |
| 02 报 `Download ... failed` / 卡在下载 | `ASR_MODEL_ROOT` 为空且离线 | 设 `ASR_MODEL_ROOT` 指向已缓存的 `_asr_model` 目录（含 faster-whisper small 文件） |
| 07 报 `Missing ... base_timeline.mp4` | 没跑 06 | 先跑 `05`（出 24 镜）→ `06`（裁切拼接）；路线 D 请把已有的 `base_timeline.mp4` 放到 `outputs/edit/` |
| 09 `matches_reference_sha256: false` | 换了字体/ffmpeg 版本/母带或只跑了部分步骤 | 看 7 项 `checks`：只要全 `true` 成片仍合格；要字节级复现需 Windows 原版 simkai/msyh + 同版本 ffmpeg 9.0.2 + 相同输入（见 [07 §6](07-assembly-and-qc.md)） |
| 中文路径/输出名乱码 | 终端编码 | 脚本内部 UTF-8 处理路径与 JSON，Python 3.10+ 可直接处理中文文件名；若控制台显示乱码，`chcp 65001` 或用 Windows Terminal |

---

## 9. 复现成功的定义

- **流程成功**：`00` 输出 `READY`；`09` 输出 7 项 `true` + `ALL_OK`；最终文件 1920×1080 / 24 fps / 2675 帧 / 111.458 s / −16.0 LUFS / 真峰值 ≤ −1.0 dBTP。
- **字节级复刻**：满足以下全部条件时，最终 MP4 与原始成片 SHA-256 相同（`10d5ca20…46a8f8`，252,892,526 字节）：相同 `base_timeline.mp4`（即同一批 24 段 LTX 镜头）或原始 base + 相同母带 FLAC `5d314dc2…4b034b` + 仓库 `records/music/asr_s01_seed20262001.json` + Windows 楷体/微软雅黑 + ffmpeg 9.0.2（Lavf/Lavc 63.1.102）。本次打包在 2026-12-27 已用原始 base 达成（[07 §6](07-assembly-and-qc.md)）。
- **生成阶段成功**：`01/04/05` 在相同权重与参数下会得到高度一致（不一定逐字节相同）的歌曲/关键帧/镜头；之后进 03/06/07→09 即得成片。