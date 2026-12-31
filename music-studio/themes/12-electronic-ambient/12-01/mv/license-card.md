# 许可卡 · 12-01 Synthwave·霓虹公路

## 成片

- 成片：`final/12-01_mv.mp4`（1280×704 / 24fps / 48.0s）
- 类型：模型级最佳配示范 MV（音乐取 best-pick 曲目精华段，非全长）
- 发布状态：**open**

## 音乐

- 模型：ace-step-1-5-xl-turbo · ACE-Step 1.5 XL Turbo
- 权重：`['diffusion_models\\acestep_v1.5_xl_turbo_bf16.safetensors', 'text_encoders\\qwen_4b_ace15.safetensors', 'text_encoders\\qwen_0.6b_ace15.safetensors', 'vae\\ace_1.5_vae.safetensors']`
- 许可：MIT License（MIT）
- 免费商用条件：allowed_unconditional
- 营收门槛：None
- 署名/标注：保留 MIT 许可声明（模型卡 README 写明 license: mit，Commercial-Ready）
- 许可来源：https://huggingface.co/ACE-Music/acestep-v15-xl-turbo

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
