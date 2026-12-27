# 发布到 GitHub（快速版）

> 完整说明（大文件策略、`gh` 命令、报错速查、发布后清单）见 [`docs/12-publish-to-github.md`](docs/12-publish-to-github.md)。仓库已在本地完成整理、脱敏、自检与首次提交（`main` 分支，**尚未配置 remote，也没有推送**）。

---

## 0. 先确认

- 仓库约 93 MB、120+ 文件，最大单文件约 22 MB（720p 预览），**可直接推，不需要 Git LFS**；
- 原始 1080p 成片（241.2 MiB）与 24 段原始镜头/关键帧 PNG **不在仓库内**，建议放 GitHub **Release 附件**（或网盘），不要提交进 git；
- 仓库不含本机用户名、不含个人路径；不含模型权重、不含 Windows 字体；
- 许可：**代码 MIT**（`LICENSE`）+ **本仓库版内容 CC BY-NC 4.0**（`LICENSE-CONTENT.md`）；逐项许可、输出授权链与“完全免费商用”选型见 [`docs/13-license-inventory.md`](docs/13-license-inventory.md)。发布时两份许可文件都要保留；
- 首次提交用了仓库级占位作者，建议推送前改成你自己的身份（§3）。

---

## 1. 方式 A：命令行推送（推荐）

1. 打开 GitHub → 右上角 **+ → New repository**；
2. Repository name 填 `local-ai-lyrics-song-music-mv-pipeline`；Description 可复制下面这句；选 **Public**；**不要勾** Add a README / .gitignore / license（本地已有，勾了会冲突）；点 **Create repository**；
3. 在本机执行：

```powershell
cd C:\Users\<你>\Desktop\video\local-ai-lyrics-song-music-mv-pipeline

# 把提交作者换成你自己（仅影响本仓库；没配过全局 git 身份也可以）
git config user.name  "你的名字或 GitHub 用户名"
git config user.email "你的 GitHub 邮箱或 用户名@users.noreply.github.com"
git commit --amend --reset-author --no-edit

# 关联远程并推送（替换 <your-github-user>）
git remote add origin https://github.com/<your-github-user>/local-ai-lyrics-song-music-mv-pipeline.git
git push -u origin main
```

第一次 `push` 时 Windows 版 Git 的 Credential Manager 会弹出浏览器登录 GitHub；若终端提示输入密码，**不能填账号密码**，请用 Personal Access Token（fine-grained，仅此仓库 `Contents: Read and write`）或先 `gh auth login`。不要把 token 写进 remote URL。

**Description 推荐（中文）**：

> 《山风跑过的地方》全本地 AI 民谣 MV 复现仓库：YuE2-3B 歌曲 → Qwen-Image 2.1 关键帧 → LTX-2.5 两阶段镜头 → 自研字幕合成 → ffmpeg 成片（含选型、提示词、日志与脚本）

**Topics 推荐（在仓库页右侧齿轮里添加）**：

`local-ai` `music-video` `ai-mv` `comfyui` `yue2` `qwen-image` `ltx-2.5` `text-to-music` `text-to-video` `image-to-video` `reproducibility` `chinese-folk` `python` `ffmpeg`

---

## 2. 方式 B：网页拖拽上传（不想敲 git 时）

1. 同 §1 第 1–2 步建一个**空仓库**；
2. 在空仓库页点 **uploading an existing file**；
3. 浏览器上传限制：一次最多 **100 个文件**、单文件 ≤ **25 MB**。本仓库 120+ 文件需要分两批（例如先传根目录文件 + `docs/` + `reproduce/` + `data/` + `records/`，再传 `assets/` 下的各子目录）；
4. **不要**拖入 `outputs/`、权重、1080p 成片、`config.local.json`；
5. Commit message 填 `Initial release: 山风跑过的地方 local AI MV pipeline` → **Commit changes**。

> 网页上传不会应用 `.gitignore` 的“排除”作用（只是把 `.gitignore` 文件也传上去），所以务必自己别拖入大文件/输出目录。

---

## 3. 方式 C：`gh` CLI 一键完成（已装 GitHub CLI 时）

```powershell
gh auth login
cd C:\Users\<你>\Desktop\video\local-ai-lyrics-song-music-mv-pipeline
gh repo create local-ai-lyrics-song-music-mv-pipeline --public --source=. --remote=origin --push `
  --description "《山风跑过的地方》全本地 AI 民谣 MV 复现仓库：YuE2-3B 歌曲 → Qwen-Image 2.1 关键帧 → LTX-2.5 两阶段镜头 → 自研字幕合成 → ffmpeg 成片"
gh repo edit --add-topic local-ai,music-video,ai-mv,comfyui,yue2,qwen-image,ltx-2.5,text-to-music,text-to-video,image-to-video,reproducibility,chinese-folk,python,ffmpeg
```

（PowerShell 反引号是续行符；不想分行就写成一行。若想连同提交作者一起改，先执行 §1 的 `git config` 与 `git commit --amend`，再运行 `gh repo create`。）

---

## 4. 发布 1080p 成片（放 Release，不要进 git）

**网页**：仓库右侧 **Releases → Create a new release** → Tag 填 `v1.0.0`，标题填 `《山风跑过的地方》1080p 成片（v1.0.0）` → 把 `MV_山风跑过的地方_20261217\成片\山风跑过的地方_MV_1080p.mp4` 拖进附件区 → 描述里写：

```
1920×1080 · 24 fps · 2675 帧 · 111.458 s · −16.0 LUFS · −1.9 dBTP
SHA-256: 10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8
许可：本仓库版内容 CC BY-NC 4.0（仅非商用）；代码 MIT；模型/工具/字体逐项许可见 docs/13 与 LICENSE-CONTENT.md
```

→ Publish release。然后把 Release 链接补到 `README.md` / `README.en.md` 的预览处。

**命令行（可选）**：

```powershell
gh release create v1.0.0 "C:\Users\<你>\Desktop\video\MV_山风跑过的地方_20261217\成片\山风跑过的地方_MV_1080p.mp4" `
  --title "《山风跑过的地方》1080p 成片（v1.0.0）" `
  --notes "1920×1080 · 24 fps · 2675 帧 · 111.458 s · −16.0 LUFS · SHA-256 10d5ca20…46a8f8。本仓库版内容按 CC BY-NC 4.0（仅限非商用）；详见 docs/13 与 LICENSE-CONTENT.md。"
```

---

## 5. 推完检查 5 件事

- [ ] `README.md` 首页能正常看到封面/规格/流程图/GIF，所有文档链接可点；
- [ ] `assets/preview/preview_720p.mp4` 可在 GitHub 页面播放，`assets/audio/song01_final.mp3` 可试听；
- [ ] 根目录 `LICENSE`（GitHub 识别为 MIT）与 `LICENSE-CONTENT.md` 都在；About 里 Description/Topics 已填；
- [ ] `README.en.md`、`CITATION.cff`、`PUBLISHING.md`、`docs/01`–`docs/13` 均可打开（含 docs/13 逐项许可清单）；
- [ ] `git status` 干净，仓库体积 < 100 MB，没有 `outputs/`、权重、`config.local.json`。

---

## 6. 常见报错

| 报错 | 解决 |
|---|---|
| `Support for password authentication was removed` | 用 Credential Manager 浏览器登录 / PAT / `gh auth login`，不能用账号密码 |
| `rejected … non-fast-forward` | 建仓时勾了 README 等，远程有初始提交：`git pull --rebase origin main` 再 `git push -u origin main` |
| `File … exceeds GitHub's file size limit of 100.00 MB` | 历史里混入了大文件：不要 `git add` 它；用 `git filter-repo` 清理或重新做一次干净提交 |
| `remote origin already exists` | `git remote set-url origin <新地址>` |
| 想改作者但已推送 | 本地 `git commit --amend --reset-author --no-edit` 后 `git push --force-with-lease origin main`（仅个人新仓库可行）；或以后新提交用正确身份 |
| 中文文件名变成 `%E5%B1%B1…` | 正常 URL 编码，不影响打开 |

更多细节、Git LFS 说明与发布后维护见 [`docs/12-publish-to-github.md`](docs/12-publish-to-github.md)。