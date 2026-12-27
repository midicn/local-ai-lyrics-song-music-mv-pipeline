# 12 · 发布到 GitHub

> 本仓库已在本地完成整理、脱敏、自检与首次提交（`main` 分支，**没有配置 remote，也没有推送**）。这页讲怎么把它变成公开仓库、怎么处理大文件、发布后检查什么，以及后续怎么维护。

---

## 1. 发布前先看一眼

| 检查项 | 状态 / 说明 |
|---|---|
| 仓库内容 | 约 93 MB、约 120+ 文件；最大单文件 `assets/preview/preview_720p.mp4` 约 22.2 MB（GitHub 硬上限 100 MB，建议单文件 < 50 MB）——**全部可正常直推**，不需要 LFS |
| 未入库的大文件 | 原 1080p 成片（252,892,526 B ≈ 241.2 MiB）、24 张原始 PNG、24 段 LTX 镜头 MP4、`base_timeline.mp4`、原始候选 FLAC 等（见 §3，走 Release/LFS/网盘） |
| 脱敏 | 仓库内不含本机用户名、不含 `C:\Users\…` 个人路径；路径占位符规则见 [10 §5](10-records-and-provenance.md)；本次收尾已做全仓 grep 审计 |
| 许可 | 根目录 `LICENSE`（MIT，代码）+ `LICENSE-CONTENT.md`（CC BY-NC 4.0，内容）；说明见 [09](09-licenses-and-compliance.md)。GitHub 会自动识别 `LICENSE` 为 MIT；内容许可在 About 里选 “View license” 即可，自定义说明看 `LICENSE-CONTENT.md` |
| 引用信息 | `CITATION.cff`（作者为泛化的 `local-ai-lyrics-song-music-mv-pipeline contributors`；如你想署真名/GitHub 用户名，发布前改这一处） |
| 预览与图片 | `assets/preview/`（720p 预览、封面、24 镜分镜图、20 帧成片拼图、6 帧字幕样式、3 个 GIF）、`assets/diagrams/`（3 张 SVG）、`assets/keyframes_jpg/`（24 张关键帧）、`assets/qa/`（关键帧总览与镜头抽帧条）、`assets/audio/`（母带 FLAC/MP3、3 个候选、其余四首） |
| 文档 | `README.md`、`README.en.md`、`docs/01`–`docs/13`、`PUBLISHING.md`（本页简版）、`records/verification/selftest_20261227.json` |
| 本地 git 身份 | 提交时用了仓库级占位身份（未改全局 `~/.gitconfig`）。推之前建议换成你自己的名字/邮箱，见 §5.1 |
| 不需要上传的 | `outputs/`、`reproduce/config.local.json`、`reproduce/__pycache__/`、`models/`（权重）——已在 `.gitignore` 中排除 |

---

## 2. 仓库命名、简介与 Topics

**名字**：总仓固定用 `local-ai-lyrics-song-music-mv-pipeline`（全小写英文关键词，覆盖 AI lyrics / AI song / AI music / AI MV 搜索；GitHub 允许连字符）。当前这首歌位于 `songs/01-shanfeng-mv/`；本页以下发布命令如未特别说明，均在**总仓根目录**执行。

**About（一句话描述）**——任选一条贴在仓库右上角 About → Description：

- 中文：`《山风跑过的地方》全本地 AI 民谣 MV 复现仓库：YuE2-3B 歌曲 → Qwen-Image 2.1 关键帧 → LTX-2.5 两阶段镜头 → 自研字幕合成 → ffmpeg 成片（含选型、提示词、日志与脚本）`
- 英文：`Fully local AI folk MV pipeline — YuE2-3B song, Qwen-Image 2.1 keyframes, LTX-2.5 two-stage video, custom subtitle compositor, ffmpeg final. Full prompts, logs, seeds and reproducible scripts.`

**Website**：可留空；或放 720p 预览的附件链接 / Release 页面。

**Topics（最多 20 个，建议 10–14 个）**：
`local-ai`、`music-video`、`ai-mv`、`comfyui`、`yue2`、`qwen-image`、`ltx-2.5`、`text-to-music`、`text-to-video`、`image-to-video`、`reproducibility`、`ai-art`、`chinese-folk`、`python`、`ffmpeg`、`workflow`

**用网页设置**：仓库页右侧齿轮 → Description / Website / Topics；或推完后用 `gh`（§4.3）。

**README 首屏**：GitHub 会默认渲染 `README.md`；`assets/preview/cover.jpg` 可裁一份 1280×640 左右上传到 Settings → Social preview（社交分享封面）。

---

## 3. 大文件怎么办（1080p 成片等）

GitHub 对单个文件的限制：> 50 MB 警告，> 100 MB **直接拒收**；仓库建议 < 1 GB。本仓库已经避开所有大文件，剩下原始 1080p 成片等建议这样放：

| 资产 | 大小 | 建议去处 |
|---|---:|---|
| `山风跑过的地方_MV_1080p.mp4` | 241.2 MiB | **GitHub Release 附件**（推荐）；或 Git LFS；或网盘/自建存储并只在 README 放链接 |
| 24 张关键帧 PNG / 24 段 LTX 镜头 MP4 / `base_timeline.mp4` | 合计约 0.5–1 GB | Release 附件（可打 zip 分卷）；不建议全部塞 LFS（免费 LFS 配额仅 1 GB 存储 + 1 GB/月流量） |
| 原始候选 FLAC（20262001/2/3、s02 等） | 每首约 15–25 MB | 仓库已带 s01 三个 192k MP3 试听，够对比；原 FLAC 放 Release 或网盘 |

**GitHub Release 上传步骤（网页）**：
1. 仓库右侧 **Releases → Create a new release**；
2. Tag 填 `v1.0.0`，标题 `《山风跑过的地方》1080p 成片（v1.0.0）`；
3. 描述里写规格（1920×1080 / 24 fps / 2675 帧 / 111.458 s / −16.0 LUFS / SHA-256 `10d5ca20…46a8f8`）与许可提醒（本版内容按 CC BY-NC 4.0 发布，关键帧为 Qwen Research License，**仅限非商用**，见 docs/09 与 docs/13）；
4. 把 1080p MP4 拖进 “Attach binaries by dropping them here” → Publish release；
5. 把 Release 链接补进 `README.md`（中文）与 `README.en.md` 的“下载成片”位置即可。

**为什么不用“先 commit 再删”**：Git 历史会永久保留大文件对象，仓库会一直很大；而且 GitHub 会扫描历史拒绝 > 100 MB 的对象。正确做法就是**一开始就不入库**（本仓库已如此），大文件放 Release/LFS/网盘。

**如果确实要用 Git LFS**（可选，不推荐全量）：

```powershell
git lfs install
git lfs track "*.mp4" "*.flac" "*.png"
# 仅当你决定把某些大文件提交进仓库时；会消耗 LFS 存储/流量配额
git add .gitattributes
```

> 当前仓库的 `.gitattributes` 仅做换行规范化与二进制标记，未启用 LFS。

---

## 4. 把仓库发到 GitHub（三种方法，任选其一）

> 先在 GitHub 点击右上角 **+ → New repository**：
> - Repository name：`local-ai-lyrics-song-music-mv-pipeline`
> - Description：复制 §2 的一句话
> - 可见性：**Public**（想用免费 GitHub Actions / 他人可见）
> - **不要勾** Add a README / .gitignore / license（本地已有，勾了会冲突）
> - 点 **Create repository**，页面会显示 `…or push an existing repository from the command line`。

### 4.1 方法一：命令行 `git push`（推荐）

```powershell
# 1) 进入本地仓库
cd C:\Users\<你>\Desktop\video\local-ai-lyrics-song-music-mv-pipeline

# 2) 确认你在 main 且工作区干净、提交作者正确（见 §5.1）
git status
git log --oneline -1

# 3) 关联远程（把 <your-github-user> 换成你的 GitHub 用户名；用 HTTPS 即可）
git remote add origin https://github.com/<your-github-user>/local-ai-lyrics-song-music-mv-pipeline.git

# 4) 首次推送
git push -u origin main
```

**认证**：GitHub 早已不支持账号密码。第一次 `push` 时 Git Credential Manager（Windows 版 Git 自带）会弹浏览器登录；或配置 **Personal Access Token（fine-grained，仅此仓库 Contents: Read and write）** 当作密码；或先装 GitHub CLI 并 `gh auth login`（见 4.3）。

**安全提醒**：不要把 token 写进 remote URL 或脚本里；不要把 `config.local.json`（如放了本机路径/密钥）提交进去。

### 4.2 方法二：网页拖拽上传（不想用命令行时）

> 仅在本地仓库没有初始化 git、或你不愿处理命令行时用。网页一次最多拖 100 个文件、**单文件 ≤ 25 MB**；本仓库约 120+ 文件，需要分两批（建议先传根目录文件 + `docs/` + `reproduce/` + `data/` + `records/`，再传 `assets/` 下的目录）。中文文件名可正常显示。

1. 在新仓库页点 **uploading an existing file**；
2. 分批拖入文件/文件夹（保留目录结构：`docs/`、`reproduce/`、`data/`、`records/`、`assets/`、`reproduce/shots_data.py` 等）；
3. Commit message 填 `Initial release: 山风跑过的地方 local AI MV pipeline` → **Commit changes**；
4. 注意：**不要**把 `outputs/`、权重、1080p 成片拖进去；网页上传不会带 `.gitignore` 过滤，需自己别拖。
5. 上传完对照仓库文件的根目录应看到：`.gitattributes`、`.gitignore`、`README.md`、`README.en.md`、`LICENSE`、`LICENSE-CONTENT.md`、`CITATION.cff`、`PUBLISHING.md`、`docs/`、`reproduce/`、`data/`、`records/`、`assets/`。

> 更推荐方法一：一条 `git push` 完整保持文件、时间与提交结构，也方便以后更新。

### 4.3 方法三：GitHub CLI `gh`（一键建仓 + 推送 + 设简介）

```powershell
# 安装（任选）：winget install --id GitHub.cli -e   /   scoop install gh   /   https://cli.github.com
gh auth login                       # 选 GitHub.com → HTTPS → 浏览器登录
cd C:\Users\<你>\Desktop\video\local-ai-lyrics-song-music-mv-pipeline
gh repo create local-ai-lyrics-song-music-mv-pipeline --public --source=. --remote=origin --push `
  --description "《山风跑过的地方》全本地 AI 民谣 MV 复现仓库：YuE2-3B 歌曲 → Qwen-Image 2.1 关键帧 → LTX-2.5 两阶段镜头 → 自研字幕合成 → ffmpeg 成片"
# 推完再补 topics 与主页
gh repo edit --add-topic local-ai,music-video,ai-mv,comfyui,yue2,qwen-image,ltx-2.5,text-to-music,text-to-video,reproducibility
# 用 CLI 发 Release 并发附件（可选）
gh release create v1.0.0 "C:\Users\<你>\Desktop\video\MV_山风跑过的地方_20261217\成片\山风跑过的地方_MV_1080p.mp4" `
  --title "《山风跑过的地方》1080p 成片（v1.0.0）" `
  --notes "1920×1080 · 24 fps · 2675 帧 · 111.458 s · −16.0 LUFS · SHA-256 10d5ca20…46a8f8。仅限非商用（见 LICENSE-CONTENT.md）。"
```

（多行反引号是 PowerShell 续行符；请确认每条命令的 `--description` 参数没有被换行截断。）

---

## 5. 推送前后要注意的几件事

### 5.1 修改提交作者（本地当前是占位身份）

本仓库的首次提交为了方便，用的是仓库级占位身份（不是你的 GitHub 账号）。想让 GitHub 正确归属你的头像/用户名，请在**推送前**执行：

```powershell
cd C:\Users\<你>\Desktop\video\local-ai-lyrics-song-music-mv-pipeline
git config user.name  "你的名字或 GitHub 用户名"
git config user.email "你的 GitHub 邮箱（可用 用户名@users.noreply.github.com）"
git commit --amend --reset-author --no-edit          # 仅有一个提交时最简单
# 如果已经推上去了，需要强推改写历史（个人新仓库安全）：
# git push --force-with-lease origin main
```

如果已经 `push` 且仓库是公开的、不想改写历史：以后的新提交用正确身份即可（旧提交头像显示为占位）。**不要把真实私人邮箱写进公开提交**——可用 GitHub 提供的 `ID+用户名@users.noreply.github.com`。

### 5.2 推送报错速查

| 现象 | 原因 | 解决 |
|---|---|---|
| `remote: Support for password authentication was removed` | 用了账号密码 | 用 Git Credential Manager 浏览器登录，或 PAT（作为密码），或 `gh auth login` |
| `! [rejected] main -> main (fetch first / non-fast-forward)` | 建仓时勾了 README/LICENSE，远程已有提交 | `git pull --rebase origin main` 后再 `git push -u origin main`（解决冲突后继续） |
| `remote: error: File … is 123.45 MB; this exceeds GitHub's file size limit of 100.00 MB` | 历史里混入了大文件 | 用 `git filter-repo --path <大文件> --invert-paths` 清理后强推；或重新 `git init` 一次干净提交（本仓库当前首次提交是干净的，不应出现） |
| `fatal: remote origin already exists` | 已加过 origin | `git remote set-url origin <新地址>` |
| 推上去后 README 图片裂了 | 大小写/路径与仓库不一致，或文件未 `git add` | 本地确认文件存在且提交包含；GitHub 路径区分大小写（Windows 不区分，容易漏）；用全仓链接检查脚本复核 |
| 中文文件名显示成 `%E5%B1%B1…` | 正常 URL 编码 | 不影响访问与渲染；README 内链接用中文原文件名即可 |
| `git status` 出现 `config.local.json` / `outputs/` | `.gitignore` 未生效或曾强制添加 | 运行 `git rm -r --cached outputs`、`git rm --cached reproduce/config.local.json` 后提交 |
| GitHub 把仓库语言标成 HTML/JavaScript | 统计按字节数，JS/CSS/HTML 少量但占比可能被算进去 | 无碍；可加 `.gitattributes` 的 `linguist-documentation`/`linguist-vendored` 调整，或忽略 |

### 5.3 推送后 5 分钟核对清单

- [ ] 仓库首页 README 正常渲染：首屏规格表、Mermaid 图、图片（封面/分镜/GIF）、13 篇文档链接全部可点；
- [ ] 点开 `assets/preview/preview_720p.mp4` 能在 GitHub 页面内播放；`assets/audio/song01_final.mp3` 能试听；
- [ ] About 区：Description、Website、Topics 已填；License 显示 **MIT**（GitHub 自动识别 `LICENSE`）；`LICENSE-CONTENT.md` 在根目录可见；
- [ ] `README.en.md`、`LICENSE`、`LICENSE-CONTENT.md`、`CITATION.cff`、`PUBLISHING.md`、`docs/01`–`docs/13` 全部 200 可访问；
- [ ] 仓库右上角 **Insights → Pulse / Community Standards** 无缺项（有 CODE_OF_CONDUCT / CONTRIBUTING 可选，不强制）；
- [ ] 仓库体积 < 100 MB（Settings 或 `git count-objects -vH` 看 `.git` 大小）；
- [ ] Release 已上传 1080p 成片（如选择放 Release），README 里加上了 Release 链接；
- [ ] 需要的话设置 **Social preview**（用 `assets/preview/cover.jpg` 裁 1280×640）与 **Pin repository**。

### 5.4 打 tag 与后续更新

```powershell
# 首次正式发布打附注 tag（可选）
git tag -a v1.0.0 -m "Initial public release: 山风跑过的地方 local AI MV pipeline"
git push origin v1.0.0

# 以后修改了文档/脚本
git add -A
git commit -m "docs: 补充 xxx"
git push
```

> 以后每次改动**不要**顺手把 `outputs/`、权重、1080p 成片加进 git；若要更新 1080p 成片，在 GitHub Release 页面编辑附件（删旧传新）并更新记录的 SHA-256。

---

## 6. 关于公开仓库的合规提醒

- 仓库采用 **MIT（代码）+ CC BY-NC 4.0（内容：文档、提示词、成片、预览、关键帧、歌曲）** 的双许可；请保留根目录两份许可文件与 README 的声明，不要删掉非商用条款；
- **不要**把 YuE2 / Qwen-Image / LTX 等权重上传到本仓库或 Release（体积巨大且受各自许可约束；本仓库不重新分发任何权重）；
- 商用前请读 [09 · 许可与合规](09-licenses-and-compliance.md) 与 [13 · 逐项许可清单与“完全免费商用”选型](13-license-inventory.md)：本仓库版内容 CC BY-NC 4.0；Qwen-Image 2.1 为 Qwen Research License（仅研究/评估，非商用）；YuE2 为 CC BY-NC 4.0 + 个人创作者许可（个人输出可商用、公司需授权）；LTX-2.5 为 LTX-2.x 社区许可（年营收 < 1000 万美元有条件免费商用）；Gemma 4 与 Qwen3-VL 上游为 Apache-2.0；Windows 字体不可再分发；文档已给出“零门槛全免费商用”组合与逐项条件；
- 如你所在平台要求“AI 生成内容”标识，本片片头/片尾/音频标签已有标识（见 [09 §4](09-licenses-and-compliance.md)）；发布到 B 站/YouTube 时在投稿页勾选“AI 生成内容”即可。

---

## 7. 发布后还能做什么（可选）

1. **同步 Release**：`v1.0.0` 附件放 1080p 成片 + 24 镜 zip + 24 张 PNG zip；在 `README.md` 的“下载/预览”处加一行 Release 链接；
2. **补英文说明**：`README.en.md` 已提供速览，后续可把 `docs/01`、`02`、`08` 翻成英文；
3. **社区化**：加 `CONTRIBUTING.md`（欢迎提交自己用这套脚本做的 MV，放 `showcase/`）、`CODE_OF_CONDUCT.md`、Issue 模板；
4. **持续集成（可选）**：GitHub Actions 在无 GPU 的 runner 上只能做“静态检查”（`python -m py_compile reproduce/*.py`、预检离线模式、文档链接检查），**不能**跑 04/05 的 GPU 推理。若加 CI，记得用 `ASR` 相关 skip 条件，别让 workflow 因无字体/无权重失败。

---

一句话总结：**本地 `git push -u origin main` → 网页补 Description/Topics → 建 Release 传 1080p 成片 → 按 §5.3 逐项核对**，仓库就发布完成了。发布过程中如需帮忙（如改作者、清理历史、加英文翻译、排查 push 报错），把报错贴出来即可。