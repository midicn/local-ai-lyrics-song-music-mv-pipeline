# 许可卡 · 19-01 雨夜书房·Lo-fi 学习

## 成片

- 成片：`final/19-01_mv.mp4`（1280×704 / 24fps / 48.0s）
- 类型：模型级最佳配示范 MV（音乐取 best-pick 曲目精华段，非全长）
- 发布状态：**pending_review**（ACE Music V1 Flash 输出：公开下载先挂起，对比/教学可用，待许可复核或授权后放开）

## 音乐

- 模型：ace-music-v1-flash · ACE Music V1 Flash INT8
- 权重：`['checkpoints\\ace_music_v1_flash_int8_convrot.safetensors']`
- 许可：ACE Music v1 Flash Community License Agreement（ACE Music v1 Flash Community）
- 免费商用条件：allowed_with_conditions
- 营收门槛：USD 500,000 年收入（超出须通知并在 90 天后取得书面授权）
- 署名/标注：展示 “ACE Music” 并链接 https://acemusic.ai；NOTICE: “ACE Music v1 Flash is licensed under the ACE Music v1 Flash Community License Agreement, Copyright © 2026 TimeDomain, Inc. All Rights Reserved.”
- 许可来源：https://huggingface.co/ACE-Music/ACE-Music-V1-Flash

## 画面与工具

- 关键帧：Z-Image Turbo（`z_image_turbo_nvfp4` + `qwen_3_4b_fp4_mixed` + `ae`；来源 `Tongyi-MAI/Z-Image-Turbo` / `Comfy-Org/z_image_turbo` 打包）；许可 **Apache-2.0**：可免费商用；若分发权重/代码须保留版权与许可声明，成片建议标注 AI 生成。
- 视频：LTX-2.5 22B distilled NVFP4（`Lightricks/LTX-2.5`：transformer、gemma4 文本编码器、video/audio VAE、latent upscaler）；许可 **LTX-2.x Community License**（2026-08-11，2026-11-11 修订）：年营收低于 1000 万美元的实体可免费商用/生产使用；达到或超过 1000 万美元须先取得付费商业许可；输出权利不归 Licensor 主张，但输入、输出及后续使用由使用者负责，须遵守适用 AI 透明/标注/内容凭证等法规要求，不得移除或绕过水印/元数据/安全措施。
- 字幕与合成：FFmpeg 9.0.2（GPLv3 essentials 构建，本地 CLI 工具，不随成片包分发二进制；工具许可不改变成片归属）；字幕字体 Noto Serif SC / Noto Sans SC（SIL OFL 1.1，OFL 原文随仓库 `core/fonts/` 保存）。
- 质检与字幕对齐：faster-whisper-small（MIT，`Systran/faster-whisper-small`）；网页导出 mp4-muxer 5.2.2（MIT，仅工作台使用）。
- 字幕文案：第 1 批主题原创分镜字幕/歌词（无第三方歌词、无歌手名、无版权旋律）

## 对外口径与限制

- 模型许可允许免费商用（附条件；非全部为 OSI 开源许可）+ 建议标注 AI 生成 + 不保证独占版权
- 不得写“绝对无版权风险”；商用前请按各模型许可原文核对署名、营收门槛、AI 标注与服务化条款
- 本卡为生成时记录摘要；许可原文快照、权重哈希与完整台账见 `models/` 与 `batches/batch-01/provenance-ledger.json`

_许可卡更新：2026-12-31T17:08:41+08:00；成片生成与 QA 时间见 `qa.json`、`storyboard.json`、`records/`_
