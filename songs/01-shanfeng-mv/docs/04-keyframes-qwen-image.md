# 04 · 关键帧：Qwen-Image 2.1 Base（INT8）逐镜出图

> 流水线 **第 04 步**。输入是 24 段英文场景描述 + 统一风格后缀；输出是 24 张 1920×1088 写实风景关键帧，作为 LTX-2.5 图生视频的首帧。
> 脚本：`reproduce/04_gen_keyframes.py`；数据：`data/shotlist.json`；记录：`records/mv/kf_log.jsonl`；成图：原项目 `关键帧/sXX.png`（仓库内 1920×1088 JPEG 副本在 `assets/keyframes_jpg/`）。

![24 镜关键帧总览](../assets/preview/storyboard_24.jpg)

---

## 1. 为什么是 Qwen-Image 2.1 Base，而不是其它 10 个模型

完整 11 模型横评见 [02 · 模型选型](02-model-selection.md)。结论一句话：图像模型负责的是**风景审美与质感**，不是人物一致性——本项目是纯风景 MV，因此选型侧重“构图、光影、细节、无人物是否干净”。

| 维度 | Qwen-Image 2.1 Base | 本题最接近的备选 |
|---|---|---|
| 画质评级（三主题人像 99 张评测） | **S** | Turbo（S，但速度版细节略输）/ SenseNova U1.6（A+）/ MOSS（A） |
| 1024² 单张中位耗时 | 13.6 s | SenseNova 3.1 s / Z-Image 4.6 s / Qwen Turbo 5.3 s / MOSS 18.2 s |
| 风景 & 光影 | 体积光、大气层次、胶片颗粒表现稳定 | MOSS 风景也强但慢且显存更紧；SenseNova 快但 1M 上下文对纯文生图优势用不上 |
| 可用精度 | **INT8 权重** 7.26 GB（15B 级模型压到 24 GB 内） | 其它多为 FP8/BF16 |
| 许可 | 🔴 **Qwen Research License**（仅 research/evaluation 等非商业用途；商用须另取得书面许可） | 见 [09 · 许可](09-licenses-and-compliance.md) 与 [13 · 逐项许可](13-license-inventory.md)；Apache-2.0 替代：MOSS Image / SenseNova U1.6 / Z-Image Turbo |

**代价**：Base 比 Turbo 慢 2.5 倍（13.6 s vs 5.3 s @1024²）；但实测 1920×1088 出 24 张总耗时也只有 **800.5 s（约 13.3 分钟）**，只占本 MV 生成阶段（出图 800.5 s + 视频 3619.1 s = 4419.6 s ≈ 73.7 分钟）的约 18%，所以没为速度换 Turbo。

---

## 2. 输入设计：24 个镜头怎么来的

### 2.1 时间轴切分规则

- 成片 24 fps，总长 **111.4583 s = 2675 帧**；切点对齐歌词句子的 ASR 边界（见 [03](03-music-yue2.md)、[06](06-subtitles-overlay.md)）。
- **有歌词的 18 句 = 18 个镜头**（s02–s09 主歌 1+副歌 1 共 8 句；s12–s19 主歌 2+副歌 2 共 8 句；s22–s23 尾段 2 句）；
- **无歌词的 6 个器乐镜头**：s01 前奏（0–8.92 s，0.70 s 起叠片头字）、s10–s11 第一间奏（44.96–55.13 s，约 10.2 s）、s20–s21 第二间奏（90.96–101.42 s，约 10.5 s）、s24 尾奏（109.79–111.46 s，叠片尾字）。
- 每个镜头的**成片目标帧数** `target_frames = round((end−start) × 24)`；各镜最后一帧的舍入误差由 06 步 `-frames:v target_frames` 精确裁齐。

### 2.2 提示词三段式

```
最终 prompt = shot["scene"] + " " + STYLE（每个镜头相同）
negative    = NEG（每个镜头相同）
```

**统一风格后缀 `STYLE`**（脚本内硬编码，`04_gen_keyframes.py`）：

```text
Ultra-detailed photorealistic cinematic 16:9 widescreen landscape film still, shot on a full-frame cinema camera
with a 24mm lens, breathtaking pristine Chinese mountain countryside, lush greens and warm golden sunlight,
volumetric light, rich atmospheric depth, crisp natural detail, fine film grain, natural vivid color grading,
National Geographic documentary quality, no people, no human figures, no text, no letters, no subtitles,
no watermark, no logo.
```

**统一负向提示词 `NEG`**：

```text
person, people, human, figure, silhouette, crowd, hands, face, text, letters, subtitle, watermark, logo,
cartoon, anime, illustration, painting, 3d render, CGI, lowres, blurry, oversaturated, deformed, distorted,
frame border, split image, collage
```

**设计要点**：
- `no people` 在正/负向里各写一次：纯风景 MV 必须保证每帧都无人。
- 构图强制 `16:9 widescreen` + `24mm lens`：宽银幕风景感；出图 1920×1088 略高于 16:9，06 步裁上下各 4 px 得 1920×1080。
- 每个 `scene` 独立写：主体 + 光线（晨光/午后金光/黄昏紫粉）+ 视角（航拍/贴地/微距/低机位仰拍）+ 氛围。镜头之间按“**清晨 → 上午 → 午后 → 黄昏 → 暮色 → 星空**”的光线时间线推进，恰好对应歌词从“清晨翻过山梁”到“黄昏坐在石上”再到“听牧铃回家乡”。
- 副歌（L05–L08、L13–L16）两遍同一句歌词**不重复用同一张图**：第二遍换机位（s06 低机位草甸 → s16 仰拍山坡；s07 云擦过山肩 → s17 云海山脊+孤树；s08 贴地航拍 → s18 高空追风；s09 云顶远眺 → s19 河谷云散），形成“情绪递进”。

---

## 3. ComfyUI 工作流与参数（8 节点）

全部为 ComfyUI 0.49.1 内置节点：

| 节点 id | class_type | 输入 → 输出 | 关键参数 |
|---:|---|---|---|
| 1 | `UNETLoader` | → MODEL | `unet_name=qwen_image_2.1_int8_convrot.safetensors`, `weight_dtype=default` |
| 2 | `CLIPLoader` | → CLIP | `clip_name=qwen3vl_8b_int8_convrot.safetensors`, `type=qwen_image`, `device=default` |
| 3 | `VAELoader` | → VAE | `vae_name=qwen_image_2.1_vae_bf16.safetensors` |
| 4 | `TextEncodeQwenImage21` | prompt + negative + images → CONDITIONING×2 | `prompt=scene+STYLE`, `negative_prompt=NEG`, `resolution=1024`, `images={}`（**纯文生图，不接任何参考图**）, `vae=[3,0]` |
| 5 | `EmptyLatentImage` | → LATENT | `width=1920`, `height=1088`, `batch_size=1` |
| 6 | `KSampler` | MODEL+COND×2+LATENT → LATENT | `steps=25`, `cfg=1.0`, `sampler_name=euler`, `scheduler=simple`, `denoise=1.0`, `seed=202618200+idx` |
| 11 | `VAEDecode` | samples+VAE → IMAGE | — |
| 12 | `SaveImage` | → PNG | `filename_prefix=shanfeng_mv/kf/sXX` |

- **seed 规则**：`202618200 + (idx−1)`，s01=202618200 … s24=202618223（可预测、可复现，任一镜头都能凭 seed 单独重抽）。
- **CFG=1.0 + euler/simple 25 步**：Qwen-Image 官方蒸馏/量化模型的推荐采样，稳定不炸图，25 步足够。
- `TextEncodeQwenImage21` 的 `resolution=1024` 只影响文字编码器的 token 预算；实际潜空间尺寸由节点 5 的 1920×1088 决定。
- 脚本带断点续跑：已存在且 >200 KB 的 `sXX.png` 会 `SKIP`，`--force` 重抽；可只跑指定镜（如 `python 04_gen_keyframes.py s03 s07`），日志逐行追加到 `outputs/records/kf_log.jsonl`。

---

## 4. 24 镜逐项表（时间轴 / 歌词 / 帧数 / seed / 耗时 / 画面）

> 统计：**24 张全部一次采用**；总耗时 **800.5 s**（32.1–36.4 s/张），占实时钟 1920×1088 的 Qwen-Image 2.1 Base INT8 单镜开销。成片帧数=该镜在 2675 帧里占的帧数；`gen_len = 8n+1` 是第 05 步 LTX 的生成帧数（≥ 成片帧数，多的帧被 06 裁掉）。

| 镜号 | 歌词 / 定位 | 时间 (s) | 成片帧 | gen_len | 关键帧 seed | Qwen 耗时 | 画面（中文速览） |
|---|---|---|---:|---:|---:|---:|---|
| s01 | 前奏（无词） | 0.000–8.917 | 214 | 217 | 202618200 | 36.4 s | 黎明航拍：层叠青山、谷间云海、第一缕金光 |
| s02 | L01 清晨翻过一道青青山梁 | 8.917–13.500 | 110 | 113 | 202618201 | 32.1 s | 清晨山脊草坡，远处蓝绿层峰，野花点点 |
| s03 | L02 露水打湿我的旧布鞋帮 | 13.500–18.125 | 111 | 113 | 202618202 | 33.2 s | 微距：逆光草叶上的露珠，金绿焦外 |
| s04 | L03 松林抖落一夜浅浅月光 | 18.125–22.708 | 110 | 113 | 202618203 | 33.3 s | 晨雾松林，斜射光束，针叶挂露，树梢淡月 |
| s05 | L04 溪水叮咚敲醒沉睡村庄 | 22.708–26.500 | 91 | 97 | 202618204 | 33.2 s | 山溪流过卵石，远处白墙青瓦小村炊烟 |
| s06 | L05 山风跑过的地方 / 野花一路开放 | 26.500–31.667 | 124 | 129 | 202618205 | 33.3 s | 低角度高山野花草甸，风浪卷过，花瓣花粉飞扬 |
| s07 | L06 白云落在肩上 / 像梦一样轻扬 | 31.667–36.417 | 114 | 121 | 202618206 | 33.3 s | 厚白云低低擦过青绿山肩，云海露峰 |
| s08 | L07 我追着风奔跑 / 跑过草坡斜阳 | 36.417–41.000 | 110 | 113 | 202618207 | 33.4 s | 午后金光草坡，长影风浪，近地平线暖阳耀斑 |
| s09 | L08 把所有烦恼 / 都丢在山那边藏 | 41.000–44.958 | 95 | 97 | 202618208 | 33.2 s | 云顶山巅远眺，云海向山外散开，放射光束 |
| s10 | 间奏 1（无词） | 44.958–50.208 | 126 | 129 | 202618209 | 33.2 s | 阳光山谷航拍，蜿蜒清澈河道倒映蓝天白云 |
| s11 | 间奏 1（无词） | 50.208–55.125 | 118 | 121 | 202618210 | 33.3 s | 微距野花与两只蝴蝶，光尘漂浮 |
| s12 | L09 转过山坳遇见一片麦浪 | 55.125–59.750 | 111 | 113 | 202618211 | 33.3 s | 山坳里的金黄麦田，麦浪层层，蓝天白云 |
| s13 | L10 布谷声声催着夏风飞扬 | 59.750–64.292 | 109 | 113 | 202618212 | 33.3 s | 夏日绿谷树冠，阳光穿过翻飞的叶片，小鸟掠过 |
| s14 | L11 摘片树叶吹成年少模样 | 64.292–68.958 | 112 | 113 | 202618213 | 33.3 s | 逆光单片嫩叶特写，叶脉透光，金色散景 |
| s15 | L12 一路小跑惊起一地花香 | 68.958–72.708 | 90 | 97 | 202618214 | 33.3 s | 野花小径，惊起一群蝴蝶，花瓣光尘在逆光里打旋 |
| s16 | L13 山风跑过的地方 / 野花一路开放 | 72.708–77.792 | 122 | 129 | 202618215 | 33.3 s | 山坡仰拍：彩色野花铺向蓝天，花瓣横空 |
| s17 | L14 白云落在肩上 / 像梦一样轻扬 | 77.792–82.500 | 113 | 113 | 202618216 | 33.3 s | 云海漫过山脊，山脊孤树剪影，粉金朝霞 |
| s18 | L15 我追着风奔跑 / 跑过草坡斜阳 | 82.500–87.167 | 112 | 113 | 202618217 | 33.3 s | 高空快速航拍无垠翠绿草坡，金色云影掠过 |
| s19 | L16 把所有烦恼 / 都丢在山那边藏 | 87.167–90.958 | 91 | 97 | 202618218 | 33.2 s | 黄金时刻深谷航拍，银带河流，云向远方散去 |
| s20 | 间奏 2（无词） | 90.958–96.208 | 126 | 129 | 202618219 | 33.2 s | 层山日落火烧云，归鸟成 V 字掠过 |
| s21 | 间奏 2（无词） | 96.208–101.417 | 125 | 129 | 202618220 | 33.3 s | 日落山塘如镜，芦苇香蒲剪影，薄雾轻浮 |
| s22 | L17 黄昏坐在石上 / 看晚霞落进池塘 | 101.417–105.667 | 102 | 105 | 202618221 | 33.3 s | 暮色池塘特写：红橙晚霞倒映水面，金波轻荡 |
| s23 | L18 听远处牧铃 / 一声一声回家乡 | 105.667–109.792 | 99 | 105 | 202618222 | 33.2 s | 暮色山村木屋暖灯，山坡上挂着铜铃的白羊慢嚼 |
| s24 | 尾奏（无词） | 109.792–111.458 | 40 | 41 | 202618223 | 33.3 s | 暮光沉入星空：深蓝山影、最后琥珀余晖、初星 |
| **合计** | 18 句歌词 + 6 个器乐镜 | 0–111.458 | **2675** | **2760** | — | **800.5 s** | — |

> 成片帧求和：214+110+111+110+91+124+114+110+95+126+118+111+109+112+90+122+113+112+91+126+125+102+99+40 = **2675** ✓（`09_verify_final.py` 会再验一次）。

### 4.1 三个免费看得见的样本

| 前奏 s01 | 微距 s03 | 副歌 s06 | 暮色 s23 |
|---|---|---|---|
| ![s01](../assets/keyframes_jpg/s01.jpg) | ![s03](../assets/keyframes_jpg/s03.jpg) | ![s06](../assets/keyframes_jpg/s06.jpg) | ![s23](../assets/keyframes_jpg/s23.jpg) |

全部 24 张 1920×1088 JPG（q88，共约 12 MB）在 `assets/keyframes_jpg/`；LTX 只需要这 24 张图即可继续第 05 步。

### 4.2 关键帧质量自检（`records/mv/` 与 `assets/qa/`）

| 图 | 检查内容 | 结论 |
|---|---|---|
| `assets/qa/kf_sheet_a.jpg` / `_b` / `_c` | 24 张分 3 张接触表逐张过目 | 无人物、无文字/水印、无残肢/畸形、构图无分割拼贴；色彩/光线与歌词情绪对位 |
| `assets/qa/strip_s01_s03.jpg` / `strip_s04_s08.jpg` / `strip_s17_s24.jpg` | LTX 成片抽帧对比 | 详见 [07 · 质检](07-assembly-and-qc.md) |
| 项目级负向词 | `person/people/face/text/watermark/cartoon/3d render/...` | 24 张全部为写实摄影风，无卡通/文字/人物 |

---

## 5. 复现要点

```powershell
python reproduce/04_gen_keyframes.py             # 全部 24 张（已有 sXX.png >200KB 会跳过）
python reproduce/04_gen_keyframes.py s03 s07     # 只重抽部分镜头
python reproduce/04_gen_keyframes.py --force     # 全部强制重抽（会覆盖）
```

- **时间预期**：RTX 5090 Laptop 24 GB、Qwen-Image 2.1 Base INT8、1920×1088、25 步：**约 32–36 s/张，24 张约 13.3 分钟**。
- **显存**：INT8 主权重 7.26 GB + Qwen3-VL 8B int8 编码器 9.35 GB + VAE 0.68 GB，模型切换由 ComfyUI 自动换入换出；脚本运行前不主动 `/free`，若刚从 LTX/YuE 切过来建议先重启 ComfyUI 或手动 free。
- **若想换种子**：改 `04_gen_keyframes.py` 里 `seed = 202618200 + idx` 偏移即可；`kf_log.jsonl` 会记录实际 seed 与耗时。
- 本次打包未重新在 ComfyUI 上出图（见 [07 §5 自检范围](07-assembly-and-qc.md)），但 `00_preflight.py` 已验证权重文件存在且哈希与记录一致；工作流与参数逐字来自原脚本。

---

## 6. 设计取舍与观察（读过 24 条提示词后的复盘）

1. **“人物”是负向词里最长的清单**：`person, people, human, figure, silhouette, crowd, hands, face` 一串全列，再在正向 STYLE 里重复 `no people, no human figures`；24 张 QA 接触表人工核对确认无人物、无文字水印、无拼贴。
2. **“月亮 + 晨光”也可以同框**：s04 是“清晨松林”，提示词同时写 `soft pale moonlight and warm dawn sunbeams slanting...` 与 `faint pale crescent moon visible above the treetops`——用多层光线描述（月光/晨光/雾）而不是单一光源，呼应歌词“松林抖落一夜浅浅月光”。
3. **副歌重复句的视觉去重**：同一句歌词第二次出现必须换机位与构图（低机位草甸→仰拍山坡；云擦山肩→云海孤树；贴地航拍→高空追风；云顶远眺→河谷云散），否则 24 镜会显得“重播”。所有 8 个副歌镜头均按此设计。
4. **微距镜头只给 1–2 个微动作**：s03/s11/s14 是静物微距（露珠、蝴蝶、叶脉），motion 只写“草叶晃、露珠颤、翅膀开合、光尘飘”等一个动作，避免图生视频出现大幅度形变（见 [05](05-video-ltx25.md)）。
5. **1920×1088 是给 16:9 留的裁切余量**：出图 1088 高、成片 1080 高，06 步上下各裁 4 px，既保留 1088 的 8 像素对齐（h264/VAE 友好），又能得到干净的 16:9 1920×1080。
6. **光线时间线 = 歌词时间线**：s01–s05 清晨/露水/晨雾/晨光 → s06–s11 上午至正午（副歌的明亮草甸、河谷、蝴蝶）→ s12–s15 夏日午后（麦浪、叶隙阳光）→ s16–s19 黄金时刻/斜阳 → s20–s23 日落/池塘暮色/山村炊烟 → s24 暮光入星夜。24 条 scene 的光源方向与色温都按这条时间线来写。

---

## 附录 A · 24 条完整 scene 提示词（英文原文）

以下为 `data/shotlist.json → shots[].scene` 的逐字拷贝（即送入 Qwen-Image 的 `prompt` 去掉 STYLE 后缀之前的部分）；与 `reproduce/shots_data.py` 一致。

### s01 · 器乐/无词

```text
Vast breathtaking aerial view at dawn: layers of rolling lush green mountain ridges stretching to the horizon, a luminous sea of soft white clouds flowing slowly through the valleys, first golden sunlight spilling over the distant peaks, clear sky fading from soft blue to warm peach near the horizon, thin morning mist glowing in the valleys, fresh vibrant greens, serene hopeful atmosphere, wide establishing shot.
```

### s02 · 歌词 L01

```text
Morning mountain ridge: a long fresh green grassy mountain ridge winding toward distant blue-green layered peaks, warm golden sunrise light raking across the slope, scattered tiny white and yellow wildflowers in the grass, wisps of morning cloud drifting in the valleys far below, clear pale blue sky, view from the ridge top looking along the crest.
```

### s03 · 歌词 L02

```text
Extreme close-up macro view of sparkling dew drops resting on fresh green grass blades and tiny clover leaves in early morning, backlit by warm golden sunrise light, crystal-clear water droplets glowing like tiny jewels, dreamy shallow depth of field with soft green and gold bokeh, low ground-level angle.
```

### s04 · 歌词 L03

```text
Quiet pine forest in the early morning: tall straight pine trunks, soft pale moonlight and warm dawn sunbeams slanting diagonally through drifting silver mist between the branches, ferns and wildflowers on the mossy forest floor, dew sparkling on pine needles, cool teal-green palette with golden highlights, a faint pale crescent moon visible above the treetops.
```

### s05 · 歌词 L04

```text
Clear mountain stream rushing over smooth pebbles and mossy stones, small white cascades sparkling in the morning sun, surrounded by lush green grass and small wildflowers; in the soft-focus background, a peaceful tiny village of white-walled dark-tiled cottages with thin curling morning smoke nestled at the foot of green hills, warm golden dawn light.
```

### s06 · 歌词 L05

```text
Wide low-angle view of a vibrant alpine meadow bursting with colorful wildflowers, yellow, white, purple and pink blossoms covering the rolling green meadow all the way toward sunlit mountains, bright blue sky with drifting white clouds, warm sunlight, petals and golden pollen floating in the air, a strong fresh wind sweeping across the flowers.
```

### s07 · 歌词 L06

```text
Dreamy view of thick white clouds drifting low over a lush green mountain shoulder: soft clouds brushing over a grassy cliff covered with tiny wildflowers and dew, bright glowing sky with a soft sun halo, layers of green peaks emerging above a sea of clouds, luminous and ethereal, white clouds seeming to rest on the green slope.
```

### s08 · 歌词 L07

```text
Wide dynamic view of rolling emerald-green grassy slopes in golden late-afternoon light: long soft shadows across the hills, wind waves visible across the long grass, patches of wildflowers, distant layered blue hills and a low glowing golden sun near the horizon, warm lens flare, a sense of speed and freedom.
```

### s09 · 歌词 L08

```text
Breathtaking high summit vista above the clouds: a grassy mountain top in the foreground, endless layers of blue-green peaks fading into the distance, a vast sea of white clouds parting and drifting away beyond the mountains, bright open sky with radiant sunbeams fanning out, fresh clear air, feeling of release and freedom.
```

### s10 · 器乐/无词

```text
Sunlit green mountain valley with a crystal-clear winding river reflecting the blue sky and white clouds, lush forests and flower-dotted meadows along the banks, layered distant mountains, soft cloud shadows moving across the slopes, luminous summer atmosphere, vivid greens and blues.
```

### s11 · 器乐/无词

```text
Intimate macro view of a wildflower meadow in warm sunlight: orange, white and purple wildflowers in sharp detail, two delicate butterflies hovering and resting on flower petals, soft dreamy bokeh of green meadow and golden light behind, tiny sparkling pollen particles floating in the air, gentle summer breeze.
```

### s12 · 歌词 L09

```text
A hidden golden wheat field in a mountain hollow: golden ripe wheat heads rippling in wind waves under a bright summer sky with puffy white clouds, green mountain slopes framing the field, warm sunlight glowing through the wheat awns, a narrow grassy path at the edge, rich golden and green colors.
```

### s13 · 歌词 L10

```text
Lush green summer mountain valley with tall leafy trees at the edge of a meadow, sunlight filtering and sparkling through wind-tossed green leaves, a few small birds flying across the bright blue sky above a forested ridge, white clouds drifting, vibrant summer greens, refreshing breeze.
```

### s14 · 歌词 L11

```text
Close-up of a single fresh green leaf backlit by golden sunlight, translucent glowing leaf veins clearly visible, the leaf attached to a slender branch in a sunlit forest, other leaves and soft golden-green bokeh in the background, floating light motes and tiny sparkles in the air, shallow depth of field, fresh and nostalgic mood.
```

### s15 · 歌词 L12

```text
A narrow grassy wildflower path winding through a bright summer meadow, countless butterflies lifting into the air, tiny white petals and golden pollen floating in a warm breeze, flowers blooming densely on both sides, distant green hills and blue sky, golden backlight, dreamy and joyful.
```

### s16 · 歌词 L13

```text
Dramatic low-angle view looking up through a vibrant hillside of blooming wildflowers toward a bright blue sky with drifting white clouds: colorful yellow, magenta, white and purple flowers covering the slope to the horizon, radiant sun flare peeking over the ridge, fresh breeze, petals streaming across the sky.
```

### s17 · 歌词 L14

```text
A high green grassy mountain ridge rising above a vast sea of clouds: thick white clouds wrapping softly around the slope like a blanket and pouring over the ridge, one solitary leafy tree standing on the crest silhouetted against a dreamy sunrise glow, soft pink and gold sky, dew sparkling on grass, ethereal and vast.
```

### s18 · 歌词 L15

```text
Dynamic aerial view of an endless emerald-green hillside with patches of wildflowers in golden late-afternoon light: wind waves visible across the long grass, long cloud shadows sliding over the slopes, distant blue mountain silhouettes, glowing low sun and dramatic golden-rimmed clouds, sense of speed and freedom.
```

### s19 · 歌词 L16

```text
High aerial wide view of a deep green mountain valley at golden hour: a silver ribbon of river winding through forests and meadows, a sea of clouds drifting away toward a glowing distant horizon, layered mountain ridges fading into soft golden light, sunbeams piercing the clouds, vast and peaceful.
```

### s20 · 器乐/无词

```text
Sunset over layered mountains: a glowing orange, pink and purple sky filled with dramatic softly lit clouds, golden light bathing the ridges, valleys filled with a warm haze, a flock of small birds flying home in a loose V shape across the sky, rich warm cinematic colors, peaceful and nostalgic.
```

### s21 · 器乐/无词

```text
A calm mountain pond at sunset: mirror-like water reflecting a fiery pink-orange sky and glowing clouds, silhouetted reeds and cattails along the edge, a few floating lotus leaves, soft warm mist above the water, distant mountain silhouettes, golden-blue dusk mood, serene and poetic.
```

### s22 · 歌词 L17

```text
Close view of a mountain pond at dusk: glowing red, orange and pink sunset clouds mirrored perfectly in the pond water, floating lotus leaves and water grass, silhouetted reeds, golden ripples spreading across the surface, warm afterglow, deep reflections of the sky, rich and colorful.
```

### s23 · 歌词 L18

```text
Peaceful mountain village at dusk: a few small wooden farmhouses with warm glowing windows along a valley path, a rustic wooden fence, several fluffy white sheep with small copper bells grazing calmly on the twilight hillside, thin chimney smoke curling upward, birds returning to roost, soft purple-blue and warm amber dusk sky, cosy and nostalgic.
```

### s24 · 器乐/无词

```text
Twilight mountain landscape fading into starry night: soft dark blue mountain silhouettes, a last warm amber afterglow along the horizon, the first bright stars appearing in a deep clear indigo sky, a few thin clouds drifting, calm and peaceful, minimal and beautiful.
```
