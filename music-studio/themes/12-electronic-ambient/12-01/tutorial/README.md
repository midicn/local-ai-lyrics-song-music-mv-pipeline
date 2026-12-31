# 复现教程 · 12-01 Synthwave·霓虹公路

## 1. 主题规格

- BPM 104，调性 E minor，拍号 4/4，目标时长 120.0s，循环：是
- 形态：器乐；语言：none
- 模型池：ace-step-1-5-xl-turbo, minimax-music-3, ace-music-v1-flash, stable-audio-3-medium-base
- 提示词母版：`prompts/master.md`；各模型入口：`prompts/<model-slug>.txt`（本主题：`prompts/ace-step-1-5-xl-turbo.txt`, `prompts/minimax-music-3.txt`, `prompts/ace-music-v1-flash.txt`, `prompts/stable-audio-3-medium-base.txt`）；歌词：`lyrics/lyrics.txt`

## 2. 统一工作流（ComfyUI API）

| 模型 | 关键节点 | 关键参数 | 工作流文件 |
|---|---|---|---|
| ACE-Step 1.5 XL Turbo（`ace-step-1-5-xl-turbo`） | UNETLoader(acestep_v1.5_xl_turbo_bf16) + DualCLIPLoader(qwen_0.6b/4b_ace15) + TextEncodeAceStepAudio1.5 → KSampler(8 步 euler/simple cfg1) → VAEDecodeAudio | seed=2026122907 steps=8 cfg=2.0 sampler=euler | `workflow_ace-step-1-5-xl-turbo.json` |
| MiniMax Music 3（`minimax-music-3`） | UNETLoader(minimax_music3_dit_int8_convrot) + CLIPLoader(minimax_music3_text_encoder_pruned_int8_convrot) + MiniMaxMusic3TextEncode + EmptyMiniMaxMusic3LatentAudio → KSampler(30 步 euler/simple cfg1.7) → VAEDecodeAudioTiled | seed=2026122907 steps=30 cfg=1.7 sampler=euler | `workflow_minimax-music-3.json` |
| ACE Music V1 Flash INT8（`ace-music-v1-flash`） | CheckpointLoaderSimple(ace_music_v1_flash_int8_convrot) + TextEncodeAceMusicFlash(plan_mode=use supplied plan) + EmptyAceMusicFlashLatentAudio → SampleAceMusicFlash(sampler=ab3, 15 步) → VAEDecodeAudio | seed=2026122907 steps=15 cfg=n/a sampler=ab3 | `workflow_ace-music-v1-flash.json` |
| Stable Audio 3 Medium Base（`stable-audio-3-medium-base`） | CheckpointLoaderSimple(stable_audio_3_medium_base) + CLIPLoader(t5gemma_b_b_ul2, type=stable_audio) + EmptyLatentAudio → KSampler(50 步 lcm/simple cfg7) → VAEDecodeAudio | seed=2026122907 steps=50 cfg=7.0 sampler=lcm | `workflow_stable-audio-3-medium-base.json` |

## 3. 复现步骤（本地）

```powershell
$py = 'C:\comfyui\venv\Scripts\python.exe'
$ms = 'C:\Users\lingyan\Desktop\midicn\content\local-ai-lyrics-song-music-mv-pipeline\music-studio'
& $py "$ms\core\run_theme.py" --theme 12-01 --models ace-step-1-5-xl-turbo,minimax-music-3,ace-music-v1-flash,stable-audio-3-medium-base --force
& $py "$ms\core\review_theme.py" --theme 12-01 --force
```

1. 确认 ComfyUI 在线（`http://127.0.0.1:8188`），模型文件已按 `models/model-registry.json` 就位。
2. `run_theme.py` 读取 `prompts/<model-slug>.txt` 与清洗后的歌词构建工作流（见 `core/workflows.py`），提交后保存 `raw.flac`、`workflow.json`、`recipe.json`。
3. 母带环节统一转 48 kHz 立体声、-16 LUFS、真峰值 ≤ -1 dBTP（`core/studio_common.py::master_audio`），输出 `master.wav` 与 `music_320k.mp3`。
4. `qa_audio.py` 做客观 QA（解码/采样率/声道/响度/削波/静音/时长），记录在 `recipe.json → qa`。

## 4. 关键参数速查（来自自动首选生成记录）

- 自动首选（参考）：**ACE-Step 1.5 XL Turbo（`ace-step-1-5-xl-turbo`）**，seed=2026122907，steps=8，cfg=2.0，sampler=euler
- 模型原始采样率：48000 Hz（MiniMax Music 3 / Stable Audio 3 Medium Base 实测 44100 Hz，ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 为 48000 Hz；母带阶段统一重采样到 48000 Hz）
- `prompt_sent` 原文见 `models/ace-step-1-5-xl-turbo/recipe.json`

## 5. 失败提示 / 排错

- **MiniMax Music 3 / Stable Audio 3 Medium Base 原始 44.1 kHz**：属于模型原生输出，不要误判为 QA 失败；母带阶段统一重采样 48 kHz。
- **Stable Audio 3 Medium Base 只能用 `stable_audio_3_medium_base.safetensors`**（Base），禁止误用蒸馏版 `stable_audio_3_medium.safetensors`；不参与人声主题。
- **ACE Music V1 Flash INT8 的 TextEncodeAceMusicFlash** 需要 `use_abc=false, abc='', plan_mode='use supplied plan'` 及 music_* 参数，否则节点报错；其输出默认 `release_status=pending_review`。
- **ACE-Step 1.5 XL Turbo 人声歌词**：提交前剔除歌词里的括号舞台提示（如 `(蝉鸣与木吉他分解和弦)`），否则可能被当成歌词唱出。
- **器乐主题**：ACE-Step 1.5 XL Turbo / ACE Music V1 Flash INT8 传空歌词，MiniMax Music 3 传 `[Instrumental]`。
- **显存**：单卡 24 GB，换模型前调用 ComfyUI `/free` 卸载旧模型，避免 OOM。
- **时长**：ACE-Step 1.5 XL Turbo / MiniMax Music 3 / ACE Music V1 Flash INT8 对目标时长响应较好；Stable Audio 3 Medium Base 以实际输出为准，QA 按 0.5–1.6 倍目标时长判定。
