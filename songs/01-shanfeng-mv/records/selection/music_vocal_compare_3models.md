# 三模型同词同提示词 · 悲伤抒情女声对比（约 1 分钟）

同一首歌的歌词、主题、提示词交给本地 3 个支持人声演唱且可免费商用的音乐模型各生成一版，全部为 **本地推理**，未调用任何在线模型。

## 曲目

| 顺序 | 模型 | 文件 | 时长 | 生成随机种子 | 许可证 |
| --- | --- | --- | --- | --- | --- |
| 01 | MiniMax Music 3 | `mp3/01_minimax_music3.mp3` / `flac/01_minimax_music3.flac` | 00:59.99 | 20261221 | MiniMax-Music3 Community License |
| 02 | ACE Music V1 Flash | `mp3/02_ace_music_v1_flash.mp3` / `flac/02_ace_music_v1_flash.flac` | 00:59.96 | 20261221 | ACE Music v1 Flash Community License |
| 03 | ACE-Step 1.5 XL Turbo | `mp3/03_ace_step_1.5_xl_turbo.mp3` / `flac/03_ace_step_1.5_xl_turbo.flac` | 01:00.00 | 20261222 | MIT |

- `mp3/` 为 320 kbps，已统一到约 -16 LUFS，适合直接试听。
- `flac/` 为各模型原始输出，无损保留。
- 共同提示词、歌词、时长、种子逐条记录在 `manifest.json`。

## 共同设定

**主题**：雨夜分手后的思念，悲伤、抒情的女声慢歌；72 BPM，A 小调。

**共同提示词**：

> Sad lyrical Chinese pop ballad, 72 BPM, A minor. Tender young female lead vocal with breathy, fragile emotional tone and gentle vibrato; Mandarin Chinese. Arrangement: soft solo piano, warm strings, subtle cello, brushed drums, light rain ambience. Short piano intro, vocals enter immediately, clear intimate mix, complete verse and chorus.

**共同歌词**：

```text
[Verse]
窗外的雨 下了一整夜
你留下的伞 还靠在门边
那句再见 说得太轻

[Chorus]
你走以后 世界下了雪
思念像潮水 一遍遍蔓延
如果眼泪 能换回你笑脸
我愿用一生 换一个晴天
```

## 听感对比提示

- **MiniMax Music 3**：约 0:17 进人声，起唱前有较长的器乐引子；人声较柔、气息感明显，整体偏慢热。
- **ACE Music V1 Flash**：约 0:15 进人声，编曲和情绪推进较规整，女声清晰靠前。
- **ACE-Step 1.5 XL Turbo**：0 秒即起唱，一上来就是人声，节奏相对更紧凑；结尾有约 2 秒自然余音/静音。

## 备注

- 三版均经过本地语音识别复查，7 句歌词都完整唱出（识别结果可能有个别同音字误差，以实际听感为准）。
- ACE-Step 1.5 在第 3 次调整时把种子从 20261221 换成了 20261222，原因是原种子会花约 26 秒做前奏，导致 60 秒内唱不完歌词；歌词与提示词与其他两版完全一致，仅随机种子不同。
- 正式发布时请按各模型许可证执行：MiniMax Music 3 年营收低于 2000 万美元可免费商用、需显著标注 “MiniMax-Music3”；ACE Music V1 Flash 年营收低于 50 万美元可免费商用、公开产品需标注 “ACE Music”；ACE-Step 1.5 为 MIT，最宽松。公开发布还应按《人工智能生成合成内容标识办法》标注 AI 生成。