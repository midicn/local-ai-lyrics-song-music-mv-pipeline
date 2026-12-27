# 本地免费商用音乐模型 — 同提示词对比

## 共同提示词

```text
Lyrical and tender instrumental ballad, 68 BPM, F major, warm and nostalgic, soft felt piano lead melody, gentle cello and warm string pad, subtle sleigh bells, sparse brushed percussion entering halfway, delicate emotional build, intimate reverb, snowy winter night atmosphere, pure instrumental, no vocals, no singing, no humming, no choir.
```

- 统一 seed：`20261220`
- 统一请求时长：30 秒
- 文件说明：`flac/` 为模型原始输出；`mp3/` 为 320kbps 试听版，已统一做 `-16 LUFS` 响度归一化，方便公平比较。

## 对比文件

| 顺序 | 模型 | 文件 | 许可证与商用条件 |
|---|---|---|---|
| 1 | MiniMax Music 3 | `mp3/01_minimax_music3.mp3` | MiniMax-Music3 Community License：年营收 < 2000 万美元免费商用；商用产品/服务界面需显示 “MiniMax-Music3”；公开发布需标注 AI 生成 |
| 2 | ACE Music V1 Flash | `mp3/02_ace_music_v1_flash.mp3` | ACE Music v1 Flash Community License：年营收 < 50 万美元免费商用；公开产品需标注 “ACE Music” 并链接官网（单个音频文件不需要）；不得对外提供音乐生成服务；不得用输出训练其他 AI |
| 3 | Stable Audio 3 Medium | `mp3/03_stable_audio_3_medium.mp3` | Stability AI Community License：年营收 < 100 万美元免费商用，商用需注册；输出归用户，可分发商用 |
| 4 | ACE-Step 1.5 XL Turbo | `mp3/04_ace_step_1.5_xl_turbo.mp3` | MIT：可商用、可再分发，无署名与营收门槛（本机为补齐 `qwen_0.6b_ace15` 文本编码器后的输出） |

## 备注

- 全部为本机 ComfyUI 本地生成，无在线模型调用。
- 4 条均为约 30 秒的纯器乐输出，已检查时长、峰值与静音段，无超过 2 秒的静音。
- 原始 `flac/` 未做响度处理，保留模型原样输出。