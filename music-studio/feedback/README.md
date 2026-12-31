# 反哺台账（feedback）

> 运行管线时发现的问题、修复措施、好工具与流程改进统一记在这里，再由内容同步通道写成 AI 学院（ai.midicn.com）的 `studio/fixes/*`、`studio/updates/*` 与 Studio `/pipelines/` 的更新说明。

## 结构

- `ledger.jsonl`：一行一条记录的扁平索引（追加写入，唯一真源）。
- `candidates/`：运行中发现但尚未复核/未落地的候选条目（每条一个 JSON，文件名 `fb-YYYY-MM-DD-NNN.json`）。
- `applied/`：已复核、已修复并验证的记录（同 ID JSON 文件；同时追加到 `ledger.jsonl`）。

## 字段

| 字段 | 说明 |
|---|---|
| `id` | `fb-YYYY-MM-DD-NNN`，全局唯一 |
| `kind` | `bug_fix` / `improvement` / `tool` / `prompt` / `license` / `performance` / `workflow` |
| `subsystem` | `audio_mastering` / `mv_compose` / `mv_subtitles` / `mv_audio_segment` / `site` / `pipeline` 等 |
| `title` / `symptom` / `root_cause` / `fix` | 问题与修复的可读摘要 |
| `theme_ids` / `model_slugs` / `found_in` | 触发主题、模型 slug、批次 |
| `files_changed` / `verification` | 改动文件与验证结果（含量化指标） |
| `status` | `candidate` / `ready` / `applied` / `rejected` |
| `reusable_lesson` | 可写进教程/知识文章的通用经验 |
| `site_targets` | 反哺目标（`ai:/studio/...`、`studio:/pipelines/` 等）与对应草稿路径 |

## 流程

1. 每批运行（S2–S7）遇到问题先写 `candidates/fb-*.json`，不要直接改历史记录。
2. 复核并修复后，把记录移到 `applied/`，补 `verification` 与 `status=applied`，追加一行到 `ledger.jsonl`。
3. 同步通道（Phase 3）只读取 `ledger.jsonl` 与 `applied/*.json`，生成/更新 AI 学院修正文章与 Studio 管线说明；不反向修改运行记录。
4. 截至 2026-12-31，`ledger.jsonl` 共 8 条记录，`applied/` 已全部一一落盘：`batch-01` 原有 6 条（母带限幅振荡、MV concat 相对路径、片尾字幕重叠、MV 截段响度守卫、人声 MV 歌词对齐门禁、4-01 ACE Music 165s 母带振荡），其中 005/006 为 2026-12-31 审计时补回 `applied`；另新增 007（4-01 ACE-Step 真人署名风险挂起）与 008（batch-01 生成台账哈希链与视觉许可登记）。