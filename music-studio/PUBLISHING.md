# music-studio 发布策略：文本进 git，媒体进 GitHub Releases

## 一句话

- **git（管线仓）**：只跟踪文本、JSON、脚本、Markdown、工作流、许可快照、site-data v2 JSON。
- **GitHub Releases（`midicn/ai-music-studio`）**：托管所有大媒体包（open MP3 包、示范 MV 包、记录包）。
- **内容仓（`content/ai-music-studio/`）**：只放 data JSON（~7 个根文件 + 220 个主题 JSON）、25 秒预览（`assets/studio/previews/`，当前 45 个文件）与后续静态壳；不放大媒体。
- **pending_review 永不进公开下载包，也不导入在线工作台导出。**

## 当前 batch-01 资产（已上传 GitHub Release `studio-batch-01`，下载并校验 SHA-256）

| 资产 | 大小 | 内容 | 本地路径 |
|---|---|---|---|
| `studio-batch-01-open-mp3.zip` | 107,703,347 bytes（约 102.7 MB） | **25 首** `release_status=open` 且 QA 通过的 `music_320k.mp3` + `manifest.json` + `LICENSE.json` + `CREDITS.md`（4-01 的 ACE-Step “詞曲 李宗盛” 曲已撤下） | `music-studio/releases/studio-batch-01/` |
| `studio-batch-01-mv.zip` | 183,310,306 bytes（约 174.8 MB） | **9 支** open 示范 MV + 封面 + `manifest.json` + `LICENSE.json` + `CREDITS.md`（19-01 的 MV 因配乐 ACE Music V1 Flash 为 pending_review 不打包；人声 MV 已使用本地 ASR 对齐字幕；新增画面/字幕/字体/工具许可摘要） | 同上 |
| `studio-batch-01-records.zip` | 1,097,212 bytes（约 1.0 MB） | **626 条记录**：10 主题的 theme/recipe/workflow/compare/best-pick/lyric-check/asset/tutorial/prompt/lyrics/storyboard + MV 逐镜记录与 230 个工作流 + meta（tag 分类、模型注册、许可快照（含 Stable Audio NOTICE）、Z-Image/LTX-2.5/faster-whisper/FFmpeg/字体证据、batch 验收报告、`provenance-ledger.json`、审计报告、反馈台账、初始日志；不含音频视频；`manifest.json` 逐文件含 path/bytes/sha256） | 同上 |

- 当前状态：`site-data/downloads.json` 为 `uploaded: true`、`status: uploaded_release_verified`，并记录 2026-12-31 下载核验的 HTTP 200、字节数与完整 SHA-256（open 前缀 `a437f2bb38714437`、MV 前缀 `a324f09416359d7b`、records 前缀 `5f049b34ee403343`）。
- 重新打包或修改包内任一文件后，必须重算 SHA-256、更新 `site-data/downloads.json` 并重新上传对应资产；records 包自包含 `provenance-ledger.json` 与 `生成台账审计报告.md`，若重跑 `audit_provenance.py`，须随后重建 records 包。

## 当前口径

1. **公开统计**：36 条模型级曲目全 PASS；`release_status=open` **25 首**、`pending_review` **11 首**（10 首 `ace-music-v1-flash` 许可挂起 + 4-01 `ace-step-1-5-xl-turbo` 内容/法律挂起：全曲 ASR 发现 0–2 s 非预期真人署名“词曲 李宗盛”且漏唱第 1–2 行）。
2. **许可口径**：可免费商用（附条件；不是全部 OSI 开源）+ 建议标注 AI 生成 + 不保证独占版权 + 不承诺零法律风险。逐项许可见 `models/license-matrix.md`、`models/visual-tools-registry.json` 与各主题 `license-card.md`。
3. **记录真实性**：初始 run 日志作为历史证据原样保留，不伪造重跑日志；2026-12-29 初始日志与最终重跑稿的差异（1-01/4-01/17-01/18-01 时长、seed、created 变化，`mv_run` 旧 fail 记录，`_t*` 与空日志为调试残留）在 `batches/batch-01/logs/README.md` 说明，最终以 recipe/workflow/QA/ASR/MV 记录与 SHA 为准。

## 上传与发布顺序

```powershell
# 1) 上传/替换 Release 资产（先删同名旧资产，再 POST 到 uploads.github.com）
# 2) 下载三个资产核对 HTTP 200、字节数与 SHA-256；失败不要继续
# 3) 把 music-studio/site-data/downloads.json 的 uploaded=true、status=uploaded_release_verified
#    并写入 verified_at / verification 记录
# 4) 重新投影到 content/ai-music-studio 并运行 check_catalog
& 'C:\comfyui\venv\Scripts\python.exe' 'music-studio\core\build_site_projection.py'
& 'C:\comfyui\venv\Scripts\python.exe' 'music-studio\core\check_catalog.py'
# 5) 同步 content/ai-music-studio/data 到 sites/studio/data（保留站点独有 data/midi-locator.json）
```

## 规则

- **禁止**把 `.wav/.flac/.mp3/.mp4/.jpg/.png`、权重或 `releases/*.zip` 提交进管线 git 仓；`music-studio/.gitignore` 已忽略。
- **禁止**把 `pending_review` 曲目或 MV 放进公开下载链接、公开试听或公开统计中；`check_catalog.py` 与投影断言会拦截。
- 许可快照 `models/licenses/*` 原文不得修改（Stable Audio 许可快照 README 中 “MacBook Pro” 后的芯片型号只是硬件举例，不是模型代号）。
- 每批发布顺序固定：构建/QA → 台账审计 → 打包 → 上传 Release 并下载校验 200/SHA → 更新 downloads.json → 投影 → 站点构建 → 线上核对 → 证据记录。
- 不改 git 历史；发布相关 push 需按用户确认执行；DNS `studio.midicn.com` CNAME 需另行确认后再配。
