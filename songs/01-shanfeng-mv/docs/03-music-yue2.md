# 03 · 歌曲：YuE2-3B 从 18 句歌词到母带，再到字幕时间戳

> 这一页覆盖流水线的**第 01–03 步**：一首 111.44 秒的完整中文民谣歌曲是怎么在本机生成的、18 个候选怎么筛、母带怎么做、逐词时间戳如何成为后面 18 句字幕的“节拍器”。
> 相关文件：`data/song01.json`、`reproduce/01_gen_song_yue2.py`、`02_check_song_asr.py`、`03_master_song.py`；记录在 `records/music/`；音频在 `assets/audio/`。

---

## 1. 先有歌，才有 MV 的时间骨架

MV 的制作顺序是**先歌后画**，因为整条 111.46 秒的镜头时间轴是按歌曲的结构切出来的：

```
[Verse 1] 4 句  →  [Chorus] 4 句  →  [Verse 2] 4 句  →  [Chorus] 4 句  →  [Outro] 2 句
  L01–L04            L05–L08            L09–L12            L13–L16            L17–L18
 主歌 1 (8.9–26.5s)  副歌 1 (26.5–45.0s) 主歌 2 (55.1–72.7s) 副歌 2 (72.7–91.0s) 尾段 (101.3–109.8s)
                     ↕ 中间两段各约 10 秒纯器乐间奏，画面用 2+2 个风景镜头填补
```

- 歌名：**《山风跑过的地方》**（山野民谣 · 五首之 01），原创歌词、吉他民谣编曲。
- 母带时长 **111.44 s**；人声约 **8.98 s** 起、**109.54 s** 收，尾奏约 1.9 s（ASR 在有歌词前有轻微的 "Zither Harp" 器乐误识）。
- 歌曲先在「山野民谣五首」项目里以 5 首 × 3 seed 批量试稿；本 MV 直接复用母带 FLAC，未改旋律、未改唱词；第 07 步编码时转为 AAC 192 kbps。

### 1.1 18 句歌词全文（原创）

```text
[Verse 1]
清晨翻过一道青青山梁
露水打湿我的旧布鞋帮
松林抖落一夜浅浅月光
溪水叮咚敲醒沉睡村庄

[Chorus]
山风跑过的地方 野花一路开放
白云落在肩上 像梦一样轻扬
我追着风奔跑 跑过草坡斜阳
把所有烦恼 都丢在山那边藏

[Verse 2]
转过山坳遇见一片麦浪
布谷声声催着夏风飞扬
摘片树叶吹成年少模样
一路小跑惊起一地花香

[Chorus]
山风跑过的地方 野花一路开放
白云落在肩上 像梦一样轻扬
我追着风奔跑 跑过草坡斜阳
把所有烦恼 都丢在山那边藏

[Outro]
黄昏坐在石上 看晚霞落进池塘
听远处牧铃 一声一声回家乡
```

> 排版约定：副歌与尾段在屏幕上拆成两行（“主句”+“金色强调句”），所以脚本里每句存为 `main` 和 `accent` 两段；例如 L05 的 `main="山风跑过的地方"`、`accent="野花一路开放"`。完整结构化数据见 `data/shotlist.json → lyrics`。

### 1.2 风格提示词（YuE2 的 style）

在 `data/song01.json → style_prompt`（原始定义在 `山野民谣` 项目的 `gen_folk.py`；本仓库由 `01_gen_song_yue2.py` 读取）：

```text
Upbeat joyful Western acoustic folk, warm young female solo vocal, bright smiling tone,
Mandarin acoustic folk singer-songwriter song, warm natural solo vocal, clear Mandarin diction,
steel-string acoustic guitar (fingerpicking and gentle strumming), warm woody guitar tone,
light hand percussion, soft upright bass, pleasant memorable singable melody, pastoral poetic atmosphere,
clean warm mix, sing every lyric line clearly, short acoustic guitar intro, gentle instrumental outro.
104 BPM, G major, lively strummed acoustic guitar, tambourine, handclaps, a light whistled hook,
feeling of running freely through green mountain meadows, fresh and uplifting.
```

> ⚠️ 注意：提示词写的是 `G major`，但 YuE2 实际生成的 ABC 谱面是 **C 大调 / 104 BPM**（`K:C`、`Q:1/4=104`，见下）。音乐模型不会逐字服从调性——**以实际 ABC 为准**，而不是以 prompt 为准。这个差异在原始记录里也如实保留。

---

## 2. YuE2-3B 在 ComfyUI 里的 9 节点工作流

脚本：`reproduce/01_gen_song_yue2.py → wf_yue2()`（与原 `山野民谣_五首/脚本/gen_folk.py` 一致）。
节点都是 **ComfyUI 0.49.1 内置** `comfy_extras/nodes_yue2.py` 提供，无需自定义节点。

| 节点 id | class_type | 关键输入 | 说明 |
|---:|---|---|---|
| 1 | `CheckpointLoaderSimple` | `ckpt_name = yue2_3b_int8_convrot.safetensors` | 3.69 GiB INT8；输出 model / CLIP / VAE |
| 2 | `YuE2GenerateABC` | `clip=[1,1]`、`style`、`lyrics`、`seed`；`mode="full"`、`max_abc_tokens=8192`、`temperature=0.7`、`top_p=0.9`、`top_k=30`、`repetition_penalty=1.005`、`penalty_window=100` | 先按歌词与风格生成 **ABC 曲谱**（人声旋律 + 伴奏、和弦、速度、段落） |
| 3 | `YuE2GenerateMusic` | `clip=[1,1]`、`style`、`lyrics`、`abc=[2,0]`、`seed`；`mode="full"`、`max_duration=120.0`、`temperature=1.0`、`top_p=0.95`、`top_k=100`、`repetition_penalty=1.2`、`cfg_scale=1.0` | 依据 ABC 生成“人声 + 伴奏”的音频条件与时长（`["3",1]` 即时长，秒） |
| 4 | `ConditioningZeroOut` | `conditioning=[3,0]` | 负向条件置零（cfg 1.0 时等价于不用 CFG） |
| 5 | `EmptyYuE2LatentAudio` | `seconds=[3,1]`、`batch_size=1` | 时长取自节点 3 的时长输出 |
| 6 | `KSampler` | `model=[1,0]`、`seed`、`steps=32`、`cfg=1.0`、`sampler_name="dpm_2"`、`scheduler="sgm_uniform"`、`positive=[3,0]`、`negative=[4,0]`、`latent_image=[5,0]`、`denoise=1.0` | 32 步采样音频潜变量 |
| 7 | `VAEDecodeAudio` | `samples=[6,0]`、`vae=[1,2]` | 解码为 48 kHz 立体声 |
| 8 | `SaveAudioAdvanced` | `audio=[7,0]`、`filename_prefix="shanfeng_mv/song/s01/s01_seed<seed>"`、`format="flac"` | 保存 FLAC 原始输出 |
| 9 | `PreviewAny` | `source=[2,0]` | 把 ABC 文本透传到 history，脚本保存为 `*.abc.txt` |

**实测耗时**：单次生成 **21–39 s**（歌曲 01 的 seed 20262001 为 **36.1 s**；其它 seed 39.1 s / 39.2 s）。显存占用小于 LTX 阶段；运行前脚本会调用 `/free` 卸载别的模型。

### 2.1 产出的 ABC 曲谱（s01_seed20262001）

`records/music/abc/s01_seed20262001.abc.txt` 的头部：

```abc
X:1
T:
M:2/4
L:1/32
Q:1/4=104
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:C
% intro   → % verse → % chorus → % interlude → % verse → % chorus → % interlude → % verse
```

- **速度 104 BPM · 调性 C 大调 · 2/4 拍**；两条声部轨：`Vocal`（人声旋律）与 `Ins`（伴奏/间奏）。
- 段落序列：`intro / verse / chorus / interlude / verse / chorus / interlude / verse`；开头是一串 `z12 | z4 | z16 | z16 | …` 的休止记谱（`z` = 休止，对应 8.98 s 前奏）；间奏处 `V: Vocal` 轨为 `z` 休止让出人声，`Ins` 轨继续弹和弦分解。
- 另外两个候选的 ABC 也保留在 `records/music/abc/`：
  - `s01_seed20262002.abc.txt`：`Q:1/4=105`、`K:C`、`M:2/4`（速度接近、同调，但唱词覆盖率只有 0.333）；
  - `s01_seed20262003.abc.txt`：`Q:1/4=196`、`K:D`、`M:4/4`（拍号 4/4、速度记谱 196 与本曲 2/4、104 不可直接横向比较）。

> **一个值得记录的发现：提示词里的速度/调性，YuE2 基本不照做。** 五首歌的 style 提示词都写了 “xx BPM, X major”，但实际产出 ABC 的 `Q`/`K` 几乎全部不同（见 §3.1 对照列）。所以：① 选歌时以**实际 ABC 与试听**为准，不要拿提示词当参数表；② 想改速度/调性，改提示词作用有限，最可靠的还是换 seed 重抽或直接改 ABC 再进 `YuE2GenerateMusic`（本项目没走到那一步）。

> **改歌词/改曲式**只需改 `data/song01.json` 的 `lyrics_block` / `style_prompt`，`01_gen_song_yue2.py` 会原样传入；每次生成后记得重跑 `02_check_song_asr.py` 与 `03_master_song.py`（ASR 时间戳变了，字幕引擎的逐字对齐会自动跟着变）。

---

## 3. 18 个候选：怎么从 3 个 seed 里选，以及五首歌是怎么筛的

### 3.1 整套「山野民谣 · 五首」的筛选规则

| # | 歌名 | 曲式 / 句数 | 时长 | 提示词写的 BPM / 调 | **ABC 实际 BPM / 调** | 演唱设定 | 选定 seed | 生成耗时 |
|---|---|---|---:|---|---|---|---|---:|
| 01 | **山风跑过的地方** | Verse1(4)+Chorus(4)+Verse2(4)+Chorus(4)+Outro(2) / 18 句 | 111.44 s | 104 / G | **104 / C** | 温暖女声 + 扫弦、铃鼓、拍手、口哨 | **20262001** | 36.1 s |
| 02 | 溪水带我去远方 | Verse1(4)+Chorus(4)+Verse2(4)+Outro(2) / 14 句 | 120.00 s | 94 / D | **90 / D** | 柔和女声 + 指弹、轻笛、沙锤 | 20262014 | 36.1 s |
| 03 | 松林里的晚风 | 同上 / 14 句 | 111.16 s | 80 / C | **71 / F** | 低沉男声设定 + 指弹、口琴、大提琴 | 20262023 | 30.1 s |
| 04 | 云在草坡上散步 | 同上 / 14 句 | 109.56 s | 112 / A | **98 / E** | 明亮女声 + 弹跳扫弦、口哨 | 20262033 | 33.1 s |
| 05 | 露水打湿的清晨 | Verse1(4)+Chorus(4)+Verse2(4)+Chorus(4) / 16 句（最终版） | 120.00 s | 88 / E | **87 / G** | 清澈女声 + 指弹、轻弦乐 | 20262041 | 36.1 s |

> 说明：BPM / 调性两列来自 `records/music/abc/*.abc.txt` 头部的 `Q:1/4=…` 与 `K:…`；提示词原文见 `records/music/song_records.json`。s02 的提示词与实际同为 D 大调，仅速度 94→90；其余四首均有不同程度的偏离。

**筛选四原则**（原始记录）：
1. 时长落在 1 分 30 秒–2 分钟（五首成稿 109.56–120.00 s）；
2. 本地 faster-whisper small 逐句核对，全部歌词句都要出现（允许同音字误识）；
3. 尾句在曲终前完整收束、留出≥约 4 秒的器乐尾奏（防止 120 s 上限处被硬截；成稿末词→曲终的尾奏分别为 s01 1.9 s、s02 9.7 s、s03 4.4 s、s04 14.7 s、s05 9.1 s，s01 的 1.9 s 是全体里最短的一次，够用但不宽裕）；
4. 真峰值不能削波（`TP ≤ 0 dBTP`；成稿里 s02 初版 20262011/13 的 TP 为 +0.06/+0.01 已临界）。

**候选总数 = 18**，全部 18 个候选的 ASR 指标都在 `records/music/asr_summary.json`。几次有代表性的迭代：

- **s02 加抽**：初版 3 个 seed 的 `max_duration=112.0`，结果 20262011/12/13 时长全是 112.0 s 整、末词都卡在 111.88–111.98 s（尾句被 112 s 上限截断），且 20262011（TP +0.06）与 20262013（TP +0.01）已临界削波。于是把 `max_duration` 提到 120 s 追加 3 个 seed：**20262014** 时长 120.00 s、末词 110.26 s（留 9.7 s 尾奏）、平均 LCS 0.764、覆盖率 0.857、−15.47 LUFS / −0.56 dBTP，当选。
- **s05 删句**：最初按 18 句（含 Outro 两句）生成 3 个 seed；选定的 20262041 实际只唱到 110.9 s，ASR 覆盖率仅 0.312（平均 0.546）——Outro 两句在 120 s 内唱不完，最终版本删去 Outro、以 16 句第二次副歌收束（尾奏 9.1 s）。`records/music/song_records.json` 里保留了生成时的 18 句原始提示词。
- **s01 短版试水**：最早写过 10 句短版（seed 20261901–03，时长 74.88–89.12 s，`records/music/drafts_asr_summary_short_10lines.json`），因为达不到 1.5–2 分钟且内容单薄被弃用，改为 18 句五段式。
- **s04**：112 s 请求下，20262031 只出了 102.16 s（短于请求 10 s）且末词 101.64 s、覆盖率 0.643，未选；20262032 虽满 112.0 s 但 TP +0.29 削波；**20262033** 109.56 s、覆盖率 0.857、−14.25 LUFS / −0.82 dBTP，当选。

### 3.2 歌曲 01 的三个候选：逐项打分

试听（仓库内，192 kbps）：

| 候选 | 试听 | 生成 | 时长 | 人声首/尾词 | 平均 LCS | ≥0.6 句占比 | 均值 LUFS / 真峰值 | 结论 |
|---|---|---:|---:|---|---:|---:|---|---|
| seed **20262001** | [▶ s01_seed20262001.mp3](../assets/audio/candidates_song01/s01_seed20262001.mp3) | 36.1 s | **111.44 s** | 2.62 s（含器乐标签）→ **109.54 s**；实际起唱 ≈ 8.98 s | **0.716** | **0.833（15/18）** | −14.53 LUFS / **−0.51 dBTP** | ✅ **选定** |
| seed 20262002 | [▶ s01_seed20262002.mp3](../assets/audio/candidates_song01/s01_seed20262002.mp3) | 39.1 s | 120.00 s | 2.9 s → 108.26 s | 0.518 | 0.333（6/18） | −12.86 LUFS / **+0.12 dBTP（削波）** | 淘汰 |
| seed 20262003 | [▶ s01_seed20262003.mp3](../assets/audio/candidates_song01/s01_seed20262003.mp3) | 39.2 s | 119.96 s | **28.36 s** → 105.86 s | 0.462 | 0.389（7/18） | −14.45 LUFS / −0.34 dBTP | 淘汰 |

**为什么 20262001 胜出**：
- **唯一一个把 18 句基本唱全的候选**：15/18 句的 LCS ≥ 0.6（平均 0.716），只有 L04（ASR 明显误识为“吸水叮当…”等，LCS 0.1）以及 L09/L10（转过山坳/布谷声声，0.50/0.40）偏低；
- 尾句收在 109.54 s 后还留 1.9 s 尾奏，结尾自然完整；20262002 末词收在 108.26 s、后 11.74 s 无人声，且 18 句里只有 6 句 ≥ 0.6，后段副歌大面积对不上；20262003 在 28.36 s 前 ASR 都没检出歌词（前奏/器乐段过长或前几句缺失），覆盖率仅 0.389；
- 20262002 的真峰值 **+0.12 dBTP** 已经削波：若想降到 −1.5 dBTP 需 −1.62 dB 增益，响度会落到约 −14.5 LUFS，达不到 −16 LUFS 目标；峰值先卡死，无法两全。

**逐句 LCS（20262001）**：

| 句 | 文本 | LCS | 句 | 文本 | LCS | 句 | 文本 | LCS |
|---:|---|---:|---:|---|---:|---:|---|---:|
| L01 | 清晨翻过一道青青山梁 | 0.70 | L07 | 我追着风奔跑 跑过草坡斜阳 | 0.667 | L13 | 山风跑过的地方 野花一路开放 | 0.923 |
| L02 | 露水打湿我的旧布鞋帮 | 0.60 | L08 | 把所有烦恼 都丢在山那边藏 | 1.00 | L14 | 白云落在肩上 像梦一样轻扬 | 0.833 |
| L03 | 松林抖落一夜浅浅月光 | 0.70 | L09 | 转过山坳 遇见一片麦浪 | 0.50 | L15 | 我追着风奔跑 跑过草坡斜阳 | 0.667 |
| L04 | 溪水叮咚 敲醒沉睡村庄 | 0.10 | L10 | 布谷声声 催着夏风飞扬 | 0.40 | L16 | 把所有烦恼 都丢在山那边藏 | 1.00 |
| L05 | 山风跑过的地方 野花一路开放 | 0.923 | L11 | 摘片树叶 吹成年少模样 | 0.90 | L17 | 黄昏坐在石上 看晚霞落进池塘 | 0.615 |
| L06 | 白云落在肩上 像梦一样轻扬 | 0.833 | L12 | 一路小跑 惊起一地花香 | 0.70 | L18 | 听远处牧铃 一声一声回家乡 | 0.833 |

> **ASR 不是裁判，是筛子**：ASR 的同音错字（如把“青青山梁”写成“轻轻善良”、“野花”写成“夜花”）不影响 LCS 排序功能；真正的听感判断还是人耳——三个候选都在仓库里，建议自己听一遍再决定。

---

## 4. ASR 质检与字级对齐算法（`02_check_song_asr.py`）

### 4.1 逐候选做什么

1. **转写**：`faster-whisper` 的 `WhisperModel("small", device="cpu", compute_type="int8")`；`language="zh"`、`vad_filter=False`、`beam_size=5`、`word_timestamps=True`。用 ffmpeg 先转 16 kHz 单声道 WAV。
2. **清洗**：每句只保留 `\u4e00-\u9fff` 汉字，去标点/空格/英文。
3. **逐句对齐**：对 18 句原创歌词逐句计算**字符级最长公共子序列（LCS）比例** = LCS(原句, 全文转写) / 原句长度；同时算：
   - `avg_ratio`：18 句平均 LCS；
   - `coverage_0.6`：LCS ≥ 0.6 的句子占比；
   - `first_word / last_word`：转写第一个词起点、最后一个词终点（判断是否晚进/早收）；
   - `loudness`：ffmpeg `loudnorm=…:print_format=json` 读 `input_i / input_tp / input_lra`（测削波）。
4. **落盘**：每个候选一份 `asr_s01_seed<seed>.json`（含逐词 `w/s/e` 时间戳与完整转写），并合并 `asr_summary.json`。

**阈值不是魔法数字**：`coverage_0.6` 只是把“每句 10–14 个字里至少有 6–9 个字被 ASR 对上”作为及格线，用于把 20262001 与 20262002/3 区分开；最终读数仍应结合试听。

### 4.2 从 ASR 到字幕：逐字时间戳怎么来的

`overlay_engine.py → load_char_times()`：

```python
segs = [s for s in j["segments"]
        if s["start"] >= 8 and "Zither" not in s["text"] and "Har" not in s["text"] and len(s["text"]) >= 2]
for L, s in zip(LYRICS, segs):           # 18 句 ↔ 18 段，逐段一一配对
    for w in s["words"]:
        ww = re.sub(r"[^\u4e00-\u9fff]", "", w["w"])   # 只取汉字
        n = len(ww); dur = (w["e"] - w["s"]) / n        # 词内均分到每个字
        for k in range(n):
            times.append((w["s"] + k*dur, w["s"] + (k+1)*dur))
    assert len(times) == len(L["main"]) + len(L["accent"])   # 字数必须严格相等
```

- 过滤规则去掉前奏的 "Zither Harp"（拨弦/竖琴）器乐幻觉段；`start ≥ 8` 对应 8.98 s 的实际起唱。
- whisper 的中文 word 往往是一个词 2–4 个字，所以把词的时长**均分**给每个汉字（例如词 `[w.s, w.e]` 三个字 → 每字 `dur = (e−s)/3`）。这也是为什么每个字能“提前 0.20 s 弹入”：`t_enter = max(L.start + 0.02, t_sung − 0.20)`。
- **断言**保证 18 句每句字数与 ASR 词内汉字总数字数严格相等；如果不相等（换歌、改词、ASR 漏字），`overlay_engine` 会直接报错，逼迫你调整过滤规则——不会“悄悄错位”。
- 屏幕显示**永远取原创歌词**；ASR 只提供时间。`records/music/asr_s01_seed20262001.json` 是最终用于字幕的那份时间戳，已在仓库内，复现画面时无需重跑 ASR。

### 4.3 你重跑 `02` 时会发生什么

本仓库脚本已适配可移植路径；ASR 包可以用 `pip install faster-whisper`，或沿用作者机器上的独立目录 `<COMFYUI_DIR>/_tools/_asr_pkgs`（脚本自动尝试加入 `sys.path`，也可用 env `ASR_PKGS` 指定）。

```powershell
# Windows PowerShell 示例：对 3 个 seed 重新转写 + 打分
python reproduce/01_gen_song_yue2.py
python reproduce/02_check_song_asr.py
# 如果本机已有缓存模型目录，可指定 ASR_MODEL_ROOT 避免联网下载 small 模型
# $env:ASR_MODEL_ROOT = "C:\comfyui\_tools\_asr_model"
```

> 2026-12-27 打包校验：`02_check_song_asr.py` 已在本机对母带 FLAC 实跑通过（CPU int8 运行），输出结构（逐词时间戳 + LCS/覆盖率/首尾词/响度）与原始记录一致。由于转写基于音频，换模型/音量（母带增益 −1.47 dB）或库版本时，个别句的 LCS 会 ±0.01–0.05 浮动（本次复测平均 0.714、覆盖率 0.722，原始未加增益的候选为 0.716 / 0.833），这属于正常现象；**字幕时间轴只依赖 `records/music/asr_s01_seed20262001.json` 这份固定文件**，不需要你重新 ASR 就能复刻成片。

---

## 5. 母带处理（`03_master_song.py`）

**方法**：不做压缩、限制器或 EQ，**只做一条纯线性增益**：

```
gain_dB = min(−16.0 − input_i , −1.5 − input_tp)
```

（取两者更负的值，保证同时满足“综合响度接近 −16 LUFS”与“真峰值 ≤ −1.5 dBTP”。）

| 步骤 | 参数 | 实测（seed 20262001） |
|---|---|---:|
| 原始 FLAC 分析 | ffmpeg loudnorm 分析 | −14.53 LUFS / −0.51 dBTP / LRA 6.8 LU |
| 增益 | 纯线性 | **−1.47 dB** |
| 无损成稿 | FLAC 48 kHz / 16-bit 立体声，压缩级别 8，带 title/artist/album/track 标签（artist=`AI 生成 · YuE2-3B`、album=`山野民谣 · 五首`、track=01） | 10.33 MB |
| 成稿复测 | ebur128 / loudnorm | **−16.00 LUFS / −1.98 dBTP** |
| 试听 MP3 | libmp3lame 320 kbps · 48 kHz 立体声 · ID3v2.3 | 4.47 MB |

仓库内的 [`assets/audio/song01_final.flac`](../assets/audio/song01_final.flac) 就是这份母带；**2026-12-27 校验**：在本机用 `03_master_song.py --src <原始 s01_seed20262001.flac>` 重跑，输出的 FLAC 与仓库内母带 **SHA-256 完全一致**（`5d314dc2…034b`）。`assets/audio/song01_final.mp3` 为 320 kbps 试听版。

---

## 6. 与 MV 其余部分的接口

| 产物 | 谁消费 | 怎么消费 |
|---|---|---|
| `assets/audio/song01_final.flac`（111.44 s） | `07_composite_final.py` | ffmpeg 编码成片时作为唯一音轨（AAC 192k）；成片画面 111.458 s，音轨比画面短约 0.02 s，末尾由 `-t 111.4583` 收齐 |
| `records/music/asr_s01_seed20262001.json` | `overlay_engine.py` | 18 句逐字入场时间、金色下划线起笔时间 |
| `data/song01.json` | `01_gen_song_yue2.py`、本仓库文档 | 风格提示、歌词块、3 个候选指标、母带数据 |

---

## 7. 一句话复盘

- **歌是这条路线的“计时器”**：歌词 → 曲式 → 111.44 s → 18 句字幕区间 → 24 镜切分，全部由此派生。
- **能批量就批量，能量化就量化**：3 seed × 5 首 = 18 个候选；不靠“抽卡玄学”，用 ASR LCS、覆盖率、首尾词、LUFS/TP 四个可量化指标做初筛，再用耳朵定稿。
- **3B 模型的局限不是 bug 是约束**：咬字含糊 → 字幕只用其时间；权重 CC BY-NC 4.0（+ 2026-09-16 Individual Creator Permission：个人创作者输出可变现，公司需授权）→ 本仓库版定位非商用；调性提示不入 ABC → 以实际谱面为准。许可详见 [docs/13](13-license-inventory.md)。