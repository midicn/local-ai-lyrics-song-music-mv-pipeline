# 05 · 视频：LTX-2.5 22B（NVFP4 蒸馏版）两阶段图生视频

> 流水线 **第 05 步**，也是全片最重的一步：24 张关键帧 → 24 段 1920×1088 / 24 fps 连续运镜镜头，合计 **2760 帧、耗时 3619.1 s（60.3 分钟）**，平均 **1.31 s/帧**。
> 脚本：`reproduce/05_gen_shots.py`；数据：`data/shotlist.json → shots[].motion / gen_len / ltx_seed`；记录：`records/mv/shots_log.jsonl`；成片镜头：原项目 `镜头/sXX.mp4`。

![两阶段生成流程](../assets/diagrams/ltx_two_stage.svg)

---

## 1. 为什么是 LTX-2.5 22B（蒸馏 · NVFP4）

4 个图生视频模型同题基准（1344×768 / 121–124 帧 @24 fps，完整表格见 [02 · 模型选型](02-model-selection.md) 第 2 节）：

| 模型 | 耗时 | 实测表现 | 结论 |
|---|---:|---|---|
| **LTX-2.5 22B**（NVFP4 + latent ×2） | **92.5 s** | 人脸清晰、推进自然、动作丰富，眼鼻嘴细节最稳 | ✅ **采用**：速度/画质双第一 |
| MiniMax H3 FL2VA（NVFP4 + fl2v_turbo 4step） | 220.4 s | 画面稳、脸部保持好，但动作极保守（近似静态+轻推），慢 2.4 倍 | 备选（要更“静”的风格可用） |
| FastH3 8-step v2（int8） | 214.3 s | 动作略多，后段脸部轻微变形/漂移；无速度优势 | 淘汰 |
| Wan2.2 I2V 14B（fp8 + 4step LoRA） | 111.5 s | 身体动作最自然；但只有 832×480@16fps、无声音、脸偏软，规格更低还比 LTX 慢 | 淘汰 |

**对本片的特殊意义**：
- 本片是**纯风景、无人**，上表“人脸保持”优势用不上；真正决定采用 LTX 的是 **① 原生 24 fps 的平滑运镜/云流/草浪；② 速度最快（24 镜 60 分钟跑完）；③ 两阶段 960×544 → 1920×1088 在 24 GB 显存内稳定不爆；④ 自带音频 VAE 可同时生成环境声（虽然成片最终不采用 LTX 环境声，见 §5）。**
- 曾评估 **4K 直出/分阶段 4K**（见 `records/selection/ltx25_4k_test.md` 与 [02 §2.1](02-model-selection.md)）：分阶段 4K（2 s/49 帧）290.8 s 比直出 4K 的 502.1 s 快 42%，峰值显存 23.6 GB；但 3 s/73 帧分阶段 4K 要 506.3 s（≈2.8 分钟/秒），111 s 全片要 5 小时级。本片无 4K 要求，**定为 1080p**。

---

## 2. 输入：关键帧 + motion 提示词

每个镜头（`idx = 0..23`）：

- **首帧**：第 04 步的 `sXX.png`（1920×1088）；脚本把它复制到 `<COMFYUI_DIR>/input/shanfeng_kf_sXX.png` 供 `LoadImage` 读取（这是 ComfyUI 的输入目录约定，不改动你的原图）。
- **帧数**：`gen_len = 8n + 1 ≥ target_frames` 的最小值（LTX 要求帧数形如 8n+1）；多出的 1–7 帧在 06 步被 `-frames:v target_frames` 裁掉。
- **提示词**：`prompt = LTX_STYLE + shot["motion"] + AUDIO_SUFFIX`；建议把整段英文读一遍——motion 写的是**一个连续镜头里的运动**（相机怎么动、什么东西在动、什么氛围），不是情节。

**统一前缀 `STYLE`**：

```text
Photorealistic cinematic nature music video shot, lush pristine Chinese mountain countryside, rich natural colors,
crisp detail, smooth realistic motion, gentle wind, volumetric sunlight, fine film grain, one continuous shot,
no cuts, no people, no humans, no text, no subtitles, no watermark.
```

**统一音频后缀（所有镜头相同）**：

```text
Audio: soft natural ambience only, gentle wind and distant birds, no music, no dialogue, no singing.
```

**统一负向提示词 `NEG`**：

```text
cartoon, anime, 3d render, video game, illustration, painting, plastic, low quality, blurry, distorted, deformed,
extra objects, people, person, human, hands, crowd, jump cut, scene change, camera shake, sudden zoom, morphing,
text, subtitles, watermark, logo
```

**设计要点**：
- 每个 motion 都以**相机运动**开头（`Camera glides slowly forward...` / `Slow cinematic view...` / `the camera performs a very slow steady push-in...`），再写 1–3 个画面内运动（云飘、草浪、水波、蝴蝶、羊嚼草、铜铃晃），最后给情绪词；
- 负向专门压 `jump cut, scene change, camera shake, sudden zoom, morphing`：防范 AI 视频常见的“突然跳切/镜头乱抖/形变”；
- `no people`、`no cuts`、`one continuous shot` 在正向+负向双重强调——成片每个镜头是“一镜到底的风景空镜”，正好适合接 18 句字幕。

---

## 3. 两阶段工作流（30 个节点，全部 ComfyUI 内置）

```
Stage A（定运动/构图）  960×544，8 步
  LoadImage(关键帧) ─┐
  LTXVConditioning ──┴─► LTXVImgToVideo(strength=1.0) ─► LTXVConcatAVLatent ◄─ LTXVEmptyLatentAudio
                                                               │
        LTXVDualCFGGuider(video_cfg=audio_cfg=1.0) + ManualSigmas(9 值) + euler_ancestral + RandomNoise(seed_base)
                                                               ▼
                                                      SamplerCustomAdvanced → LTXVSeparateAVLatent
                                                               │
Stage B（精修细节）  LTXVLatentUpsampler ×2（latent-spatial-upscaler-x2-bf16）─► LTXVConcatAVLatent
        ManualSigmas(0.85, 0.7250, 0.4219, 0.0) + euler_ancestral + RandomNoise(seed_base+1)
                                                               ▼
                ┌──────────────────────────────────────────────┴─────────────────────────────┐
        VAEDecodeTiled(512/64/64/16) → 1920×1088 视频帧                      LTXVAudioVAEDecode → 环境声
                └──────────────────────────► CreateVideo(24 fps) ─► SaveVideo(MP4) ◄──────────┘
```

### 3.1 节点表（与 `build()` 逐字对应）

| 节点 id | class_type | 关键输入 / 参数 | 所属 |
|---:|---|---|---|
| 1 | `UNETLoader` | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors`, `weight_dtype=default` | 公共 |
| 2 | `CLIPLoader` | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`, `type=ltxv` | 公共 |
| 3 | `VAELoader` | `ltx-2.5-video-vae-bf16.safetensors`（视频 VAE） | 公共 |
| 4 | `VAELoader` | `ltx-2.5-audio-vae-bf16.safetensors`（音频 VAE） | 公共 |
| 5 | `CLIPTextEncode` | `text = STYLE + motion + AUDIO_SUFFIX` | 正条件 |
| 6 | `CLIPTextEncode` | `text = NEG` | 负条件 |
| 7 | `LTXVConditioning` | `positive=[5,0]`, `negative=[6,0]`, `frame_rate=24` | 条件 |
| 8 | `LoadImage` | `image = shanfeng_kf_sXX.png` | 输入 |
| 9 | `LTXVImgToVideo` | `width=960`, `height=544`, `length=gen_len`, `batch_size=1`, `strength=1.0` | Stage A |
| 10 | `LTXVEmptyLatentAudio` | `frames_number=gen_len`, `frame_rate=24`, `audio_vae=[4,0]` | Stage A |
| 11 | `LTXVConcatAVLatent` | 视频 latent [9,2] + 音频 latent [10,0] | Stage A |
| 12 | `RandomNoise` | `noise_seed = 202618300 + idx×7` | Stage A |
| 13 | `KSamplerSelect` | `euler_ancestral` | Stage A |
| 14 | `ManualSigmas` | `1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0`（9 个 sigma = **8 步**） | Stage A |
| 15 | `LTXVDualCFGGuider` | `video_cfg=1.0`, `audio_cfg=1.0`（蒸馏模型不需要 CFG 放大） | Stage A |
| 16 | `SamplerCustomAdvanced` | noise[12] + guider[15] + sampler[13] + sigmas[14] + latent[11] | Stage A |
| 17 | `LTXVSeparateAVLatent` | 把 [16] 拆回 视频 latent / 音频 latent | 过渡 |
| 18 | `LatentUpscaleModelLoader` | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | 放大 |
| 19 | `LTXVLatentUpsampler` | `samples=[17,0]` 视频 latent ×2 → 等效 1920×1088；音频 latent 不放大 | 放大 |
| 20 | `LTXVConcatAVLatent` | 放大后视频 latent [19,0] + 原音频 latent [17,1] | 过渡 |
| 21 | `RandomNoise` | `noise_seed = seed_base + 1`（精修用新噪声） | Stage B |
| 22 | `KSamplerSelect` | `euler_ancestral` | Stage B |
| 23 | `ManualSigmas` | `0.85, 0.7250, 0.4219, 0.0`（4 个 sigma = **3 步**，低噪声精修） | Stage B |
| 24 | `LTXVDualCFGGuider` | `video_cfg=1.0`, `audio_cfg=1.0` | Stage B |
| 25 | `SamplerCustomAdvanced` | noise[21] + guider[24] + sampler[22] + sigmas[23] + latent[20] | Stage B |
| 26 | `LTXVSeparateAVLatent` | 拆分最终 AV latent | 过渡 |
| 27 | `VAEDecodeTiled` | `tile_size=512`, `overlap=64`, `temporal_size=64`, `temporal_overlap=16` → 1920×1088 帧序列 | 解码 |
| 28 | `LTXVAudioVAEDecode` | 音频 latent [26,1] → 环境声音频 | 解码 |
| 29 | `CreateVideo` | `images=[27,0]`, `audio=[28,0]`, `fps=24` | 封装 |
| 30 | `SaveVideo` | `filename_prefix=shanfeng_mv/shots/sXX`, `format=auto`, `codec=auto` | 封装 |

> 工作流没有用任何自定义节点：`ComfyUI-LTXVideo`、`ComfyUI-GGUF`、`ComfyUI-Manager` 虽装在 `custom_nodes/`，但本流程的 30 个节点全部来自 ComfyUI 0.49.1 内置。

### 3.2 两阶段参数速查

| | Stage A · 定运动 | 放大 | Stage B · 精修 |
|---|---|---|---|
| 分辨率 | 960×544 | `LTXVLatentUpsampler` ×2（bf16 1.0 放大模型） | 1920×1088（等效） |
| 帧数 | `gen_len`（8n+1） | 不变 | 不变 |
| 步数 | **8 步**（9 个 sigmas） | — | **3 步**（4 个 sigmas） |
| sigma 序列 | 1.0 → 0.99375 → 0.9875 → 0.98125 → 0.975 → 0.909375 → 0.725 → 0.421875 → 0 | — | 0.85 → 0.7250 → 0.4219 → 0 |
| 采样器 | `euler_ancestral` | — | `euler_ancestral` |
| CFG | video 1.0 / audio 1.0（`LTXVDualCFGGuider`） | — | 同左 |
| 噪声 seed | `202618300 + idx×7` | — | `seed_base + 1` |
| 初始 latent | 首帧图经 `LTXVImgToVideo(strength=1.0)` 编码 | — | 上一阶段输出 latent ×2（带低噪声，相当于精修而非重画） |

- **为什么两阶段**：24 GB 显存下直接 1920×1088 采样更慢且不稳；先在 960×544 用 8 步把运动/构图定下来，潜空间放大 2 倍后再用 3 步（sigma 从 0.85 开始，加噪幅度小）补高频细节。实测既快又不画崩构图。
- **为什么 Stage B 换 seed**：Stage A 的随机噪声只负责“运动怎么走”；Stage B 用 `seed_base+1` 重新加少量噪声（sigma 0.85），用来把纹理/草叶/云丝细节“洗”出来，而大构图由放大后的 latent 锁死。这两个 seed 规则让每个镜头可单独重跑。

---

## 4. 24 镜实测表（帧数 / 双 seed / 耗时）

> `shots_log.jsonl` 共 24 条、全部 `ok`、每镜生成一次直接采用。耗时含 ComfyUI 排队/VAE 解码/存盘；平均 **1.31 s/帧**，逐镜落在 1.23–1.53 s/帧（按 `gen_len` 折算；`docs/02` 曾写 0.62–1.53 为口径笔误，以本表为准）。

| 镜号 | 时间 (s) | 成片帧 | gen_len | Stage A seed | Stage B seed | LTX 耗时 (s) | s/帧 |
|---|---|---:|---:|---:|---:|---:|---:|
| s01 | 0.000–8.917 | 214 | 217 | 202618300 | 202618301 | 331.3 | 1.53 |
| s02 | 8.917–13.500 | 110 | 113 | 202618307 | 202618308 | 147.5 | 1.31 |
| s03 | 13.500–18.125 | 111 | 113 | 202618314 | 202618315 | 147.5 | 1.31 |
| s04 | 18.125–22.708 | 110 | 113 | 202618321 | 202618322 | 147.6 | 1.31 |
| s05 | 22.708–26.500 | 91 | 97 | 202618328 | 202618329 | 123.6 | 1.27 |
| s06 | 26.500–31.667 | 124 | 129 | 202618335 | 202618336 | 168.8 | 1.31 |
| s07 | 31.667–36.417 | 114 | 121 | 202618342 | 202618343 | 156.8 | 1.30 |
| s08 | 36.417–41.000 | 110 | 113 | 202618349 | 202618350 | 147.7 | 1.31 |
| s09 | 41.000–44.958 | 95 | 97 | 202618356 | 202618357 | 123.3 | 1.27 |
| s10 | 44.958–50.208 | 126 | 129 | 202618363 | 202618364 | 168.8 | 1.31 |
| s11 | 50.208–55.125 | 118 | 121 | 202618370 | 202618371 | 156.6 | 1.29 |
| s12 | 55.125–59.750 | 111 | 113 | 202618377 | 202618378 | 147.9 | 1.31 |
| s13 | 59.750–64.292 | 109 | 113 | 202618384 | 202618385 | 147.7 | 1.31 |
| s14 | 64.292–68.958 | 112 | 113 | 202618391 | 202618392 | 147.6 | 1.31 |
| s15 | 68.958–72.708 | 90 | 97 | 202618398 | 202618399 | 120.8 | 1.25 |
| s16 | 72.708–77.792 | 122 | 129 | 202618405 | 202618406 | 168.7 | 1.31 |
| s17 | 77.792–82.500 | 113 | 113 | 202618412 | 202618413 | 147.6 | 1.31 |
| s18 | 82.500–87.167 | 112 | 113 | 202618419 | 202618420 | 147.6 | 1.31 |
| s19 | 87.167–90.958 | 91 | 97 | 202618426 | 202618427 | 120.7 | 1.24 |
| s20 | 90.958–96.208 | 126 | 129 | 202618433 | 202618434 | 166.0 | 1.29 |
| s21 | 96.208–101.417 | 125 | 129 | 202618440 | 202618441 | 168.7 | 1.31 |
| s22 | 101.417–105.667 | 102 | 105 | 202618447 | 202618448 | 132.4 | 1.26 |
| s23 | 105.667–109.792 | 99 | 105 | 202618454 | 202618455 | 129.5 | 1.23 |
| s24 | 109.792–111.458 | 40 | 41 | 202618461 | 202618462 | 54.4 | 1.33 |
| **合计** | 111.458 s | **2675** | **2760** | — | — | **3619.1 s** | 均值 **1.31** |

> 耗时最短 **s24（41 帧 → 54.4 s）**、最长 **s01（217 帧 → 331.3 s）**；剩余 85 帧（2760 − 2675）在 06 步被裁掉。`09_verify_final.py` 会核对成片总帧数 = 2675。

---

## 5. 输出文件与“被丢弃的 LTX 环境声”

每个镜头产出 `sXX.mp4`：

- 视频：**1920×1088、24 fps、`gen_len` 帧**（H.264，由 ComfyUI `SaveVideo` 写出）；
- 音频：LTX 音频 VAE 按 `Audio: soft natural ambience only...` 提示同时生成的**环境声**（风声/鸟鸣）。
- **MV 不使用 LTX 的音频**：06 步拼接时 `ffmpeg -an` 去掉所有镜头音轨，只保留第 03 步的 YuE2 歌曲母带作为成片唯一音轨。LTX 音频分支的作用是让 `LTXVDualCFGGuider(audio_cfg=1.0)` 的联合音视频潜变量在生成时保持完整（LTX-2.5 是音视频联合模型，直接关掉音频分支反而偏离训练/推理套路）。
- “注意声音不用于成片”这一点在 `records/mv/shots_log.jsonl` 的 prompt 里每个镜头都能看到 `no music, no dialogue, no singing`——防止环境声里混入旋律/人声，虽然最终丢弃，但避免音频分支“抢戏”影响画面运动。

---

## 6. 质检与可见素材

| 素材 | 内容 |
|---|---|
| `assets/preview/preview_720p.mp4` | 成片 720p 预览（CRF 29，21 MB），含完整字幕/片头片尾 |
| `assets/preview/gif_title.gif` / `gif_chorus.gif` / `gif_outro.gif` | 片头、副歌、片尾 3 段动态 GIF（约 3–6 MB/个） |
| `assets/preview/final_frames_20.jpg` | 成片 20 帧拼图：覆盖 24 镜中的代表帧，可快速肉眼扫片 |
| `assets/qa/strip_s01_s03.jpg` / `strip_s04_s08.jpg` / `strip_s17_s24.jpg` | LTX 成片抽帧条（每镜首/中/尾帧）与原关键帧对比 |
| 原项目 `质检/` | 抽帧条与质检图来源 |

**质检关注点**（对应 LTX-2.5 常见失效模式，与负向词一一对应）：
1. **人物/动物乱入**：纯风景设定，负向已列 people/person/human/hands/crowd；
2. **镜头跳切/突变**：`one continuous shot, no cuts` + 负向 `jump cut, scene change, camera shake, sudden zoom`；
3. **形变（morphing）**：微距/水面/云最易发生；负向列 `morphing, distorted, deformed, extra objects`；`fps` 24 原生输出，不做补帧，所以不会有光流伪影；
4. **构图漂移**：两阶段精修在 0.85 sigma 起步的 latent 上只降噪 3 步，大幅保住了 Stage A 确定的首帧构图；
5. **字幕安全区**：07 合成时字幕压在画面下方 1/6（见 [06](06-subtitles-overlay.md)），24 镜全部是“上方天空/山脊留白”的风景构图，字幕不会挡住视觉主体。

---

## 7. 4K 压测结论（本片未启用，供后续参考）

同一台 RTX 5090 Laptop 24 GB 上对 LTX-2.5 的两阶段 4K 流程单独跑过（详见 `records/selection/ltx25_4k_test.md`）：

| 方式 | 流程 | 输出 | 帧数 | 步数 | 耗时 |
|---|---|---|---:|---|---:|
| 原生直出 4K | 单阶段 3840×2176 | 3840×2176 → 裁 3840×2160 | 49 帧 / 2.04 s | 8 | 502.1 s |
| **分阶段 4K（2 s）** | 1920×1088 基座 → ×2 潜空间 → 4K 精修 | 3840×2176 | 49 帧 / 2.04 s | 8 + 3 | **290.8 s（快 42%）** |
| 分阶段 4K（3 s 成片） | 同上 | 3840×2176 | 73 帧 / 3.04 s | 8 + 3 | 506.3 s（≈2.8 分钟/秒 4K） |

- 峰值显存 **23.6 GB**（几乎把 24 GB 用满）；
- 结论：**要 4K 就走“1080p 基座 → ×2 潜空间 → 3 步精修”，比直出快约 42%**，解码必须 `VAEDecodeTiled`；
- 换算到 111 s 全片 ≈ 5 小时级，而 1080p 只需 60.3 分钟，因此本片定为 1080p。若未来要 4K：改 05 脚本为 4K sigmas/输出即可，或沿用上一支 4K MV《云阶雪未归》的 Real-ESRGAN 后处理超分（原说明估算约 20–25 分钟）。

---

## 8. 复现

```powershell
python reproduce/05_gen_shots.py               # 全部 24 镜（已有 outputs/shots/sXX.mp4 >200KB 会跳过；断点续跑安全）
python reproduce/05_gen_shots.py s01 s24       # 只重生成指定镜
python reproduce/05_gen_shots.py --force       # 全部重跑（覆盖）
```

- **前置**：`outputs/keyframes/s01.png … s24.png` 已由 04 生成到 `SHOTS_DIR`/`KF_DIR`（见 `reproduce/config.py`；默认 `outputs/shots`、`outputs/keyframes`）；脚本会自动把关键帧拷进 ComfyUI 的 `input/` 目录。
- **时间预期**：约 **60 分钟**（24 镜串行；最短 54 s 最长 331 s）。没有并发提交——24 GB 显存只能跑一条 LTX 管线，排队反而省显存交换。
- **显存**：LTX-2.5 22B NVFP4 约 17.4 GiB + Gemma 4 12B INT8 约 14.3 GiB（ComfyUI 按需换入）+ VAE 1.4 GiB + upsampler 0.9 GiB + 视频 VAE 解码；24 GB 勉强够，不要同时开浏览器硬件加速/其他大模型。
- **失败处理**：脚本遇 `FAIL / TIMEOUT` 会打印日志并 `exit 1`，已完成的镜头会 `SKIP`，修复后直接再跑同一条命令即可续跑。
- 本次打包未重新在 ComfyUI 上跑 05（见 [07 §5](07-assembly-and-qc.md)）；工作流 30 节点、sigmas、seed 规则与原脚本逐字一致，`00_preflight.py` 已验证 5 个 LTX 权重存在且哈希一致。

---

## 附录 B · 24 条完整 motion 提示词（英文原文）

以下为 `data/shotlist.json → shots[].motion` 的逐字拷贝；实际送入 `CLIPTextEncode` 的正向文本是 `STYLE + motion + AUDIO_SUFFIX`（见 §2）。

### s01 · 器乐/无词

```text
Vast wide aerial shot at dawn over endless rolling green mountain ridges and a luminous sea of clouds: the clouds drift slowly through the valleys like a gentle river, the first golden sunlight gradually brightens the distant peaks, thin mist glows, the camera performs a very slow steady push-in toward the sunrise; serene and majestic.
```

### s02 · 歌词 L01

```text
Camera glides slowly forward along the crest of the fresh green grassy mountain ridge: grass and tiny wildflowers sway gently in the morning breeze, wisps of cloud drift through the valleys below, warm golden sunlight slowly brightens the slope; smooth steady forward movement.
```

### s03 · 歌词 L02

```text
Macro shot of fresh green grass blades and clover covered in sparkling dew drops: a gentle morning breeze makes the grass blades sway softly, the dew drops glisten and tremble in the warm backlight, soft golden bokeh sparkles in the background, slow smooth push-in.
```

### s04 · 歌词 L03

```text
Slow cinematic view inside a pine forest in the early morning: pale silver mist drifts slowly between the tall trunks, soft sunbeams and fading moonlight shimmer through the swaying pine branches, pine needles gently shake and release tiny sparkling dew drops, ferns sway; very slow upward tilt and push-in.
```

### s05 · 歌词 L04

```text
Slow steady shot following a clear mountain stream as it flows and sparkles over pebbles and mossy stones: water ripples and small cascades rush continuously, glints of sunlight flicker on the surface, grass and wildflowers sway on the bank, thin chimney smoke curls gently above the distant village; the camera pushes slowly forward along the stream.
```

### s06 · 歌词 L05

```text
A strong fresh mountain wind sweeps across an alpine meadow full of colorful wildflowers: waves of wind roll through the flowers and green grass, colorful petals and golden pollen drift and fly through the air, white clouds glide slowly across the bright blue sky, the camera glides slowly forward and low over the flower field.
```

### s07 · 歌词 L06

```text
Soft white clouds flow slowly over the lush green mountain shoulder and wildflowers like a gentle river: the grass and tiny flowers sway in a light breeze, the clouds curl and drift softly upward, the sky glows with a warm sun halo, the camera cranes gently upward; dreamy and weightless.
```

### s08 · 歌词 L07

```text
Dynamic low aerial tracking shot flying fast and smoothly over rolling green grassy slopes in golden afternoon light: waves of wind visibly ripple through the grass, wildflowers stream past, long shadows slide across the hills, the low sun glows warmly with gentle lens flares, the camera moves quickly forward like chasing the wind.
```

### s09 · 歌词 L08

```text
High wide aerial shot above the clouds: the camera pulls back very slowly to reveal endless blue-green peaks, the white clouds drift apart and flow away beyond the mountains, radiant sunbeams fan out across the sky and valley, grass on the foreground summit sways gently; calm, expansive and liberating.
```

### s10 · 器乐/无词

```text
Smooth aerial glide forward over a sunlit green mountain valley: the winding river sparkles and flows, reflections of white clouds shimmer on the water, cloud shadows sweep slowly across the forested slopes and meadows, wildflowers sway along the banks, the camera floats gently forward.
```

### s11 · 器乐/无词

```text
Macro shot of wildflowers in a sunlit meadow: butterflies flutter gently from petal to petal and slowly open and close their wings, flowers sway in a soft breeze, golden pollen particles drift and sparkle in the backlight, dreamy bokeh shimmers, slow smooth push-in.
```

### s12 · 歌词 L09

```text
Waves of wind roll continuously across a golden ripe wheat field in a mountain hollow: the wheat heads ripple and bow in silvery-gold waves, puffy white clouds drift slowly across the bright blue sky, warm sunlight glints on the wheat awns, the camera glides slowly forward through the golden field.
```

### s13 · 歌词 L10

```text
Camera tilts slowly upward from lush green tree canopies to the bright summer sky: a strong warm summer wind flutters and tosses the leaves with dancing sunlight sparkles, a few small birds glide smoothly across the blue sky, white clouds drift lazily, fresh and lively summer atmosphere.
```

### s14 · 歌词 L11

```text
Close-up of a fresh green leaf backlit by golden sunlight: the translucent leaf flutters and quivers gently in the breeze, glowing veins shimmer as light passes through, soft bokeh circles twinkle behind, tiny light motes float in the air, very slow push-in, gentle and nostalgic.
```

### s15 · 歌词 L12

```text
Camera glides slowly forward along a wildflower-lined grassy path: a flutter of butterflies rises and scatters into the air, tiny white petals and golden pollen drift and swirl in the warm sunlight, wildflowers sway on both sides, sparkling backlight; light, breezy and joyful.
```

### s16 · 歌词 L13

```text
Low-angle shot looking up through a sloping meadow of blooming wildflowers toward the blue sky: wind sweeps across the hillside, flowers and grass sway in rolling waves, colorful petals stream and dance across the sky, white clouds drift smoothly, warm sun flare glows at the ridge, the camera slowly tilts upward.
```

### s17 · 歌词 L14

```text
Dreamy wide shot of a green mountain ridge above a sea of clouds: thick white clouds pour slowly and smoothly over the grassy slope like a soft waterfall, the lone tree on the ridge sways gently in the wind, the sunrise glow slowly warms the sky, the camera drifts slowly sideways; ethereal and tranquil.
```

### s18 · 歌词 L15

```text
Fast low aerial glide chasing waves of wind across an endless emerald-green hillside in golden hour: grass ripples in long rolling waves, wildflower patches stream past, cloud shadows and golden light sweep over the slope, the camera moves swiftly forward with smooth cinematic motion; exhilarating and free.
```

### s19 · 歌词 L16

```text
High aerial glide over a deep mountain valley: the river glints and winds below, clouds drift slowly away beyond the distant ridges as if carrying worries away, sunbeams fan across the horizon, the camera floats smoothly forward and upward; serene and expansive.
```

### s20 · 器乐/无词

```text
Wide cinematic sunset shot over layered mountains: the glowing clouds drift slowly and shift in color from gold to orange and pink, warm light fades gently on the ridges, a few small birds fly smoothly across the sky toward the distance, the camera pans very slowly across the horizon.
```

### s21 · 器乐/无词

```text
Slow cinematic glide across a calm mountain pond at sunset: gentle ripples spread across the mirror-like water and sway the reflection of the fiery pink-orange sky, reeds and cattails sway softly on the bank, warm mist floats above the surface, the camera moves slowly sideways.
```

### s22 · 歌词 L17

```text
Close slow shot of a mountain pond at dusk: the fiery sunset clouds are reflected in the water while gentle golden ripples spread slowly across the surface, the reflection shimmers and drifts, lotus leaves bob softly, reeds sway in the foreground, the camera pushes in very slowly.
```

### s23 · 歌词 L18

```text
Quiet dusk shot of a peaceful mountain village: several white sheep graze slowly and gently on the hillside, small copper bells around their necks swaying, warm window lights glow softly, thin chimney smoke curls upward, small birds glide home across the purple-amber sky, the camera pushes in very slowly.
```

### s24 · 器乐/无词

```text
Calm twilight landscape gradually falling into a starry night: the last warm amber glow along the horizon slowly fades, stars twinkle softly in the deep indigo sky, thin clouds drift slowly, the camera holds almost still with a gentle drift; peaceful ending.
```
