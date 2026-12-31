# 模型许可矩阵（license-matrix）

> 更新：2026-12-31；音频权威登记见 `model-registry.json`，视觉/工具见 `visual-tools-registry.json`，原文快照在 `licenses/` 与 `core/fonts/`。

**口径修正（2026-12-31）**：本表 4 个音频模型中只有 ACE-Step 1.5 XL Turbo 是 MIT 无条件开源商用；MiniMax Music 3、ACE Music V1 Flash INT8、Stable Audio 3 Medium Base 均为“开放权重 + 社区许可/附条件免费商用”，不是 OSI 认证的开源无条件商用许可。

| 模型 slug | 模型 | 许可 | 免费商用条件 | 营收门槛 | 服务化 / 托管 | 署名要求 | 默认公开状态 |
|---|---|---|---|---|---|---|---|
| ace-step-1-5-xl-turbo | ACE-Step 1.5 XL Turbo | MIT License | 允许（无条件） | 无 | 无服务化限制（MIT） | 保留 MIT 许可声明（模型卡 README 写明 license: mit，Commercial-Ready） | open |
| minimax-music-3 | MiniMax Music 3 | MiniMax-Music3 Community License | 允许（附条件） | USD 20,000,000 年收入（超出需书面授权） | 允许托管/服务化，但须满足 §4 安全保障；年收入 > 2000 万美元另行授权 | 界面显著展示 “MiniMax-Music3” | open |
| ace-music-v1-flash | ACE Music V1 Flash INT8 | ACE Music v1 Flash Community License Agreement | 允许（附条件） | USD 500,000 年收入（超出须通知并在 90 天后取得书面授权） | 音乐生成服务化需另行书面授权（whatever your revenue）；游戏/视频编辑器/助手等嵌入式用途、纯人工制作交付、免费研究演示除外 | 展示 “ACE Music” 并链接 https://acemusic.ai；NOTICE: “ACE Music v1 Flash is licensed under the ACE Music v1 Flash Community License Agreement, Copyright © 2026 TimeDomain, Inc. All Rights Reserved.” | pending_review |
| stable-audio-3-medium-base | Stable Audio 3 Medium Base | Stability AI Community License Agreement | 允许（附条件） | USD 1,000,000 年收入（超出许可终止，需企业授权） | 允许商用（含托管的服务/API），须注册并在超 100 万美元年收入时取得企业授权 | “Powered by Stability AI”；NOTICE: “This Stability AI Model is licensed under the Stability AI Community License, Copyright © Stability AI Ltd. All Rights Reserved” | open |

## 统一对外口径
- 模型许可允许免费商用（附条件）；建议标注 AI 生成；不保证独占版权。
- ACE Music V1 Flash INT8（`ace-music-v1-flash`）输出：生成、对比、教学照常，公开素材库下载默认 `pending_review`，待核对许可/取得授权后再放开。
- Stable Audio 3 Medium Base（`stable-audio-3-medium-base`）只使用 `stable_audio_3_medium_base.safetensors`（Base），严禁调用蒸馏版 `stable_audio_3_medium.safetensors`；仅参与器乐主题。
- 原生采样率：ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 为 48000 Hz；MiniMax Music 3 / Stable Audio 3 Medium Base 实测为 44100 Hz（母带统一重采样 48000 Hz）。
- 许可原文快照（2026-12-29 经 hf-mirror.com 取得）：
  - ace-step-1-5-xl-turbo — `licenses/ace-step-1-5-xl-turbo_ACE-Step-1.5-xl-turbo_README.md` sha256 `9cd512227aa80bc7572d09c318d5e3acc584bad1a7b5230ea03fa07220dbb6db`
  - ace-step-1-5-xl-turbo — `licenses/ace-step-1-5-xl-turbo_ACE-Step-1.5_README.md` sha256 `69d69b89e313706b93b420b13aa6232259b207a1cd19b0b70358d166e8e451a0`
  - minimax-music-3 — `licenses/minimax-music-3_MiniMax-Music3_LICENSE.txt` sha256 `b21d12df2adae59dad3fcf80c1d81492654c662342f497d9a9770198c9317e58`
  - minimax-music-3 — `licenses/minimax-music-3_MiniMax-Music3_README.md` sha256 `dc5ff8e4b5b2bc61192fa40ae38a5256ae80090685037c7de860fa36dc6a3046`
  - ace-music-v1-flash — `licenses/ace-music-v1-flash_ACE-Music-V1-Flash_LICENSE.txt` sha256 `a1a67b8bb86ac2b13a203a5029acf119c79b72f6e7c8715d848d5fe1316a4f16`
  - ace-music-v1-flash — `licenses/ace-music-v1-flash_ACE-Music-V1-Flash_LICENSE-APACHE-2.0.txt` sha256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`
  - ace-music-v1-flash — `licenses/ace-music-v1-flash_ACE-Music-V1-Flash_README.md` sha256 `412cf5000017ae1e731eee94428d598c454703f3c3a7c5fd73aede232f69877e`
  - stable-audio-3-medium-base — `licenses/stable-audio-3-medium-base_Stable-Audio-3-medium-base_LICENSE.md` sha256 `d6f6b1a4dce5c852bd6d7d9482d002baf0ccdb71e662250b73be9eec8764ee8d`
  - stable-audio-3-medium-base — `licenses/stable-audio-3-medium-base_Stable-Audio-3-medium-base_NOTICE` sha256 `66f856d7da72797f528fca46b7c80634ab481f917bfe020960e123d84b19f75f`
  - stable-audio-3-medium-base — `licenses/stable-audio-3-medium-base_Stable-Audio-3-medium-base_LICENSE_GEMMA.md` sha256 `e77acc0d3163bb7534675045c584b4d04b387b529239fc4b3647da0a01ba4745`
  - stable-audio-3-medium-base — `licenses/stable-audio-3-medium-base_Stable-Audio-3-medium-base_README.md` sha256 `18e424bf3eadb0375c64121c3dc7c6ff38de0ce7fd053b68c753ea356428bac7`

## 视觉与工具许可（batch-01 示范 MV）

权威登记、权重文件 SHA-256、许可快照哈希见 `visual-tools-registry.json`。

| 模型 / 工具 | 许可 | 免费/开源商用口径 | 关键义务 |
|---|---|---|---|
| Z-Image Turbo（关键帧） | Apache-2.0 | 可免费商用；OSI 开源许可 | 分发权重/代码保留版权与许可声明；不得暗示背书；成片建议标注 AI |
| LTX-2.5 22B distilled NVFP4（图生视频） | LTX-2.x Community License（2026-08-11，2026-11-11 修订） | 年营收 < USD 10,000,000 的实体可免费商用；达到/超过须付费商业许可；非 OSI 开源 | 遵守 Attachment A 使用限制；遵守 AI 透明度/标注义务；不得移除水印/元数据/安全机制；分发权重/衍生模型附完整许可 |
| faster-whisper-small（ASR / 歌词门禁） | MIT | 可免费商用/开源 | 本地工具，不随包分发；分发时保留版权与许可 |
| FFmpeg 9.0.2 essentials（本地合成） | GPL-3.0（`--enable-gpl --enable-version3`） | 开源；本地 CLI 工具，不随成片包分发 | 不改变成片归属；如分发二进制须履行 GPL 义务 |
| Noto Serif SC / Noto Sans SC（字幕字体） | SIL OFL 1.1 | 可免费商用/开源 | 随字体附 OFL 原文；不得单独出售字体 |
| mp4-muxer 5.2.2（在线工作台封装） | MIT | 可免费商用/开源 | 保留版权与许可声明 |

**再次强调**：以上为记录与核对摘要，不构成法律意见，也不承诺“零法律风险”。对外发布/商用前应按许可原文核对营收门槛、署名、服务化与 AI 标注义务。

