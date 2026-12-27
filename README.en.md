# Local AI Lyrics → Song → Music → MV Pipeline

> **A fully local, end-to-end AI music-video pipeline.** Lyrics → AI composition & vocals → shot list → keyframes → image-to-video → subtitles & packaging → mastering & final cut, all on one local workstation. No online models, no cloud APIs and no stock assets.
>
> The repository is organised as **one song = one folder = one complete pipeline**. Every song folder keeps its own models, parameters, prompts, seeds, logs, benchmark evidence, reproduction scripts and licence inventory, so you can reproduce it exactly or swap models for your own subject and commercial route.

## 🎬 Featured demo: “Shanfeng Paoguo De Difang” 《山风跑过的地方》

[![Cover of Shanfeng Paoguo De Difang](songs/01-shanfeng-mv/assets/preview/cover.jpg)](songs/01-shanfeng-mv/README.md)

**111.46 s · 1920×1080 · 24 fps · original Chinese folk song · pure landscape · 100% local generation**

**▶ Watch**: [720p preview (full audio + subtitles, ~21 MB)](songs/01-shanfeng-mv/assets/preview/preview_720p.mp4) ｜ **🎧 Listen**: [master FLAC](songs/01-shanfeng-mv/assets/audio/song01_final.flac) · [MP3 320k](songs/01-shanfeng-mv/assets/audio/song01_final.mp3) ｜ **📖 See how it was made**: [full production walkthrough](songs/01-shanfeng-mv/README.en.md) ([详细中文制作过程](songs/01-shanfeng-mv/README.md)) ｜ **🎞 Visuals**: [24-shot storyboard](songs/01-shanfeng-mv/assets/preview/storyboard_24.jpg) · [20 frames from the final](songs/01-shanfeng-mv/assets/preview/final_frames_20.jpg)

| Item | Measured result |
|---|---|
| Final video | 1920×1080 · 24 fps · 2675 frames · 111.458 s · H.264 High / AAC-LC 48 kHz stereo 192 kbps · **−16.0 LUFS** / −1.9 dBTP |
| Song | YuE2-3B INT8: 18 original Chinese lyric lines + ABC score → 1:51.44 full vocal song; seed `20262001` chosen out of 3 seeds, mastered with −1.47 dB gain to −16.0 LUFS |
| Visuals | 24 keyframes at 1920×1088 (Qwen-Image 2.1 Base INT8, 800.5 s total) → 24 two-stage LTX-2.5 shots (3,619.1 s ≈ 60.3 min) → per-frame Pillow subtitle compositor + ffmpeg assembly (243.1 s) |
| Machine time | Steps 04→07 (visual generation + assembly) ≈ **78.3 min** on an RTX 5090 Laptop 24 GB; excludes writing lyrics/prompts, ASR QC and human review |
| Song page | [songs/01-shanfeng-mv/README.en.md](songs/01-shanfeng-mv/README.en.md) (English quick tour) · [README.md](songs/01-shanfeng-mv/README.md) (full Chinese walkthrough with every parameter, prompt, seed, log and pitfall) |
| Licence verdict | **The existing cut is NOT cleared for commercial use**: code is MIT, while song 01 content is CC BY-NC 4.0; keyframes are Qwen-Image 2.1 Research License; subtitles used Windows system fonts; YuE2 and LTX-2.5 have their own commercial conditions. See [Licensing](#licenses) and [docs/13](songs/01-shanfeng-mv/docs/13-license-inventory.md) |

> What is committed here: the 720p preview (~21 MB), 24 keyframe JPGs, master and candidate audio, and the complete scripts/data/logs/docs. The original 1080p master is 252,892,526 bytes and exceeds GitHub’s 100 MB per-file limit, so it is not committed. Its SHA-256 is `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8` and is recorded in [`data/original_outputs.sha256`](songs/01-shanfeng-mv/data/original_outputs.sha256); see [docs/12](songs/01-shanfeng-mv/docs/12-publish-to-github.md) for Git LFS / GitHub Releases.

---

## Repository layout: one song, one pipeline

The repository root intentionally contains only **two homepage READMEs + one `songs/` directory**. Each song lives in its own self-contained folder:

```
local-ai-lyrics-song-music-mv-pipeline/
├─ README.md                          ← Chinese umbrella homepage
├─ README.en.md                       ← this English umbrella homepage
└─ songs/
   └─ 01-shanfeng-mv/                 ← “Shanfeng Paoguo De Difang” (current demo)
      ├─ README.md / README.en.md     ← song 01 detail page (Chinese full walkthrough / this English tour)
      ├─ LICENSE                       ← MIT (scripts/code in this song folder)
      ├─ LICENSE-CONTENT.md            ← CC BY-NC 4.0 (lyrics, docs, images, audio, video, records)
      ├─ CITATION.cff / PUBLISHING.md
      ├─ docs/                         ← 01–13: overview, benchmarks, stages, reproduction, licence inventory, FAQ
      ├─ assets/                       ← 720p preview, cover, GIFs, storyboard, keyframe JPGs, audio, QA strips
      ├─ data/                         ← shot list, prompts, model manifest, candidates, licence JSON, SHA-256 list
      ├─ records/                      ← raw benchmark records, sanitised generation logs, verification output
      └─ reproduce/                    ← scripts 00–09 + overlay engine + run_all.ps1/.sh
```

| # | Song | Length / spec | Core models | Licence stance | Links |
|---|---|---|---|---|---|
| 01 | “Shanfeng Paoguo De Difang” 《山风跑过的地方》 | 111.46 s · 1080p · 24 fps | YuE2-3B → Qwen-Image 2.1 Base → LTX-2.5 22B | Code MIT; content CC BY-NC 4.0 (non-commercial) | [Walkthrough](songs/01-shanfeng-mv/README.en.md) · [Watch 720p](songs/01-shanfeng-mv/assets/preview/preview_720p.mp4) · [Listen FLAC](songs/01-shanfeng-mv/assets/audio/song01_final.flac) |

> Future songs are added as `songs/02-<slug>/`. If a new song uses a 100% free-commercial stack, it can declare its own `LICENSE-CONTENT.md` and licence inventory inside its own folder; never mix song 01’s NC assets into a commercial release.

---

## Local deployment environment

| Item | Version / configuration |
|---|---|
| Workstation | Windows (PowerShell 7) · NVIDIA GeForce RTX 5090 Laptop GPU, **24 GB VRAM** · 32 GB RAM · fully offline workflow |
| Inference host | ComfyUI **0.49.1** (built-in `nodes_yue2.py`, `nodes_qwen.py`, `nodes_lt.py`, `nodes_lt_upsampler.py`) |
| Python / DL stack | Python 3.13.14 (ComfyUI venv) · PyTorch 2.15.0+cu132 · CUDA/cuDNN/cuBLAS |
| Weights location | `C:\comfyui-models`, mapped into ComfyUI via `extra_model_paths.yaml`; **weights are not redistributed in this repo** |
| Video / image stack | ffmpeg 9.0.2 (imageio-ffmpeg 0.8.2 bundled Windows build) · Pillow 13.0.0 · NumPy 2.5.5 |
| Audio QC | faster-whisper **small** (CPU int8; used only for lyric ASR QC and subtitle word alignment) |
| Custom nodes | `ComfyUI-LTXVideo`, `ComfyUI-GGUF`, `ComfyUI-Manager` installed; the final reproduction path does not depend on them |

**Offline note**: generation talks only to local ComfyUI at `127.0.0.1:8188`. The only step that may touch the network is the very first faster-whisper run downloading the `small` model; pre-cache it and set `ASR_MODEL_ROOT` for a fully offline run.

---

## Deployed local models: files, capability scope, licences

All 9 production weights below were actually run on the RTX 5090 Laptop 24 GB. File sizes, ComfyUI subdirectories and roles are in [`data/model_manifest.json`](songs/01-shanfeng-mv/data/model_manifest.json). Licences below reflect the **2026-12-27 review**; official links and full clauses are in [docs/13-license-inventory.md](songs/01-shanfeng-mv/docs/13-license-inventory.md) and [`data/license_inventory.json`](songs/01-shanfeng-mv/data/license_inventory.json).

| # | Model | Weight file · ComfyUI folder · size | Role in song 01 / capability scope | Licence & commercial terms (2026-12-27) |
|---|---|---|---|---|
| 1 | **YuE2-3B INT8** | `yue2_3b_int8_convrot.safetensors` · `models/checkpoints` · 3.69 GiB | Lyrics + style → ABC score → **full song (vocals + accompaniment)**; full mode ~1:50–2:00; 32 steps, 3 seeds, selected `20262001` → 111.44 s | **CC BY-NC 4.0 + Individual Creator Permission (2026-09-16)**: individual creators may publish, sell, license or monetise outputs; companies/commercial entities need a separate commercial licence. Code Apache-2.0 |
| 2 | **Qwen-Image 2.1 Base INT8** | `qwen_image_2.1_int8_convrot.safetensors` · `models/diffusion_models` · 6.76 GiB | Text-only condition → keyframes; 1920×1088, 25 steps, 24 images, 32.1–36.4 s each; 13.6 s at 1024² in the benchmark (tier S) | **Qwen Research License**: research/evaluation and other non-commercial use only; commercial licensing via `model-business@notice.qwencloud.com` |
| 3 | **Qwen3-VL 8B INT8** | `qwen3vl_8b_int8_convrot.safetensors` · `models/text_encoders` · 8.71 GiB | Text encoder for Qwen-Image 2.1 | Upstream Qwen3-VL-8B-Instruct is **Apache-2.0**; pack’s own LICENSE governs the repack; **does not lift the main model’s Research License** |
| 4 | **Qwen-Image 2.1 VAE BF16** | `qwen_image_2.1_vae_bf16.safetensors` · `models/vae` · 0.63 GiB | Qwen-Image 2.1 VAE decoding | Released with Qwen-Image 2.1 under **Qwen Research License** (non-commercial) |
| 5 | **LTX-2.5 22B distilled NVFP4** | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors` · `models/diffusion_models` · 17.44 GiB | First-frame image-to-video; two-stage: 960×544 8 steps for motion → latent ×2 → 1920×1088 3-step refine, 24 fps; 24 shots at 1.31 s/frame avg, 54.4–331.3 s/shot | **LTX-2.x Community License**: free commercial use (including outputs) if annual revenue incl. affiliates **< US$10M**, subject to Attachment A (disclose machine generation when publicly distributed; no competing product; no training competing/other models; no bypassing safety/watermarks); ≥ US$10M requires a paid commercial agreement; Lightricks does not claim output ownership. Code Apache-2.0 |
| 6 | **Gemma 4 12B + LTX proj INT8** | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` · `models/text_encoders` · 14.32 GiB | LTX-2.5 text / negative conditioning | Gemma 4 base is **Apache-2.0** (Google, 2026-04-02); LTX-specific proj / repack parts follow **LTX-2.x Community License** |
| 7 | **LTX-2.5 Video VAE BF16** | `ltx-2.5-video-vae-bf16.safetensors` · `models/vae` · 1.37 GiB | Video VAE decode (`VAEDecodeTiled`, required on 24 GB) | **LTX-2.x Community License** |
| 8 | **LTX-2.5 Audio VAE BF16** | `ltx-2.5-audio-vae-bf16.safetensors` · `models/vae` · 0.34 GiB | Latent audio branch for synced ambience; **loaded but not used in the final cut** (audio is the YuE2 master) | **LTX-2.x Community License** |
| 9 | **LTX-2.5 Latent Spatial Upscaler ×2** | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` · `models/latent_upscale_models` · 0.93 GiB | 960×544 → 1920×1088 latent ×2 upscale; core of the two-stage pipeline | **LTX-2.x Community License** |

**Other tools and fonts used**

| Tool | Version | Licence | Notes |
|---|---|---|---|
| ComfyUI | 0.49.1 | GPL-3.0 | Local workflow host; called via HTTP/scripts; does not restrict output licence |
| Python / PyTorch | 3.13.14 / 2.15.0+cu132 | PSF-2.0 / BSD-3-Clause | CUDA, cuDNN, cuBLAS are NVIDIA proprietary EULAs and not redistributed |
| Pillow / NumPy | 13.0.0 / 2.5.5 | HPND / BSD-3-Clause | Per-frame subtitle compositing and numeric processing |
| faster-whisper / Whisper small / CTranslate2 / PyAV | — | MIT / MIT / MIT / BSD-3-Clause | ASR QC and word timestamps |
| ffmpeg | 9.0.2 (gyan.dev essentials) | GPLv3 (`--enable-gpl --enable-version3`) | CLI invocation does not constrain outputs; redistributing the binary requires GPLv3 compliance; `imageio-ffmpeg` wrapper is BSD-2-Clause |
| Subtitle fonts (this song) | `simkai.ttf`, `msyh.ttc`, `msyhbd.ttc` | Windows system fonts, **not committed** | For public/commercial release switch to **Noto Serif/Sans CJK** or **LXGW WenKai** (SIL OFL 1.1) |

### Capability scope and honest limits

- **What it delivers**: original Chinese lyrics → 1:50–2:00 full vocal folk song (ABC structure, 3-seed batch, ASR-based screening) → 24 landscape 1080p keyframes → 24 image-to-video shots at 1080p/24 fps → per-line/per-character cinematic subtitles → mastering (−16.00 LUFS / −1.98 dBTP) → H.264/AAC 1080p final cut; fully local and offline on one 24 GB GPU.
- **Resolution limits**: the final cut is 1080p. A 4K route was verified (1080p base → latent ×2 → 4K 3-step refine, ~42% faster than direct 4K), but 3 s of 4K took 506.3 s (~2.8 min per second), which would be ~5 hours for a 111 s film; hence 4K was not used here.
- **Model limits**: YuE2’s Chinese pronunciation is not perfect (selected candidate ASR average 0.716, coverage 0.833; human listening review still needed); LTX-2.5 landscape motion is restrained and costs 1.31 s/frame on average; the Qwen-Image benchmark was 1024×1024 portraits, not 1080p landscape A/B — it establishes “best detail and cross-seed stability in its generation”, not “always best on every landscape”.
- **Asset limits**: this repo does not contain weights, the original 1080p master, the 24 raw PNG keyframes or the 24 raw LTX shots. It ships hashes in `data/original_outputs.sha256` and full reproduction scripts. No stock images, sample music, real-person portraits or third-party icon packs were used; lyrics and shots are original local-model outputs, diagrams are hand-drawn SVG / Pillow icons.

---

## How we selected the models and parameters

**Selection principles (in priority order)**: ① must run locally and finish the whole 1080p MV on 24 GB VRAM; ② licence must be understood and recorded first; ③ same subject + same seed tests, never “it is said to be strong”; ④ quality > speed, but speed must stay sane; ⑤ reproducibility — seeds, prompts, workflow JSON and timings all logged. Full benchmark reports live in [docs/02-model-selection.md](songs/01-shanfeng-mv/docs/02-model-selection.md) and [`records/selection/`](songs/01-shanfeng-mv/records/selection/).

### 1) Image models: 11 local models × 3 subjects × 3 seeds = 99 images (2026-12-16)

Conditions: 1024×1024, identical positive/negative prompts, identical seeds (202612161/2/3), 3 subjects (ancient Chinese hanfu beauty / modern urban fashion / fantasy elf princess); timings include text encoding, sampling, VAE decode and PNG save. **Note: the benchmark used portraits; this film is pure text-to-landscape. It measures generation-level detail and cross-seed stability, not a 1080p landscape A/B.**

| Tier | Model | Median time | Licence / commercial gist | Verdict |
|---|---|---:|---|---|
| **S** | **Qwen-Image 2.1 Base (int8, 25 steps)** | 13.6 s | Qwen Research License — non-commercial only | ✅ **Used for all 24 keyframes** (quality first; not Turbo) |
| A+ | Qwen-Image 2.1 Turbo (int8) | 5.3 s | Qwen Research License — non-commercial only | Backup when speed matters; not a commercial-route fix |
| A+ | SenseNova U1.6 (8-step LoRA) | 3.1 s | **Apache-2.0** — zero-threshold commercial use | Commercial alternative; face changes across seeds → lock seed / img2img |
| A+ | MOSS Image (int8, 25 steps) | 18.2 s | **Apache-2.0** — zero-threshold commercial use | Commercial alternative; strong beauty look, slower; not needed for landscapes |
| A | FLUX.3 Klein (NVFP4, 15 steps) | 7.5 s | Community: free commercial if revenue < US$5M, with output filtering / human review / AI disclosure; fine-tuning & weight distribution need extra permission | Not used; visible drift across seeds |
| A | Krea 2 Turbo (NVFP4, 8 steps) | 12.1 s | Community: free commercial if revenue < US$1M; derivative naming “Krea 2 [Name]” + filtering duties | Not used; overly smoothed AI look |
| A/B+ | Z-Image Turbo (NVFP4, 8 steps) | 4.6 s | **Apache-2.0** — zero-threshold commercial use | Commercial alternative; 4.6 s/image, CG / high-saturation look |
| A/B+ | MiniMax H3 Image (NVFP4, 6 steps) | 3.1 s | Community: excludes EU/UK/US/KR; written licence needed if annualised revenue > US$1M or for hosted service; UI label “MiniMax-H3-Image” | Not used; three different faces across seeds |
| B+ | Fibo 2.0 Dev (int8, 30 steps) | 31.8 s | **Not verified** (not recommended for commercial use) | Rejected (too slow, softer detail) |
| B | Ming Image 0.1 Design (int8, 12 steps) | 7.6 s | **Not verified** (not recommended for commercial use) | Rejected (over-stylised) |
| Not recommended | Ideogram 4 (int8, 20 steps) | 27.4 s | Old release non-commercial; separate Ideogram 4.6 Dev licence (< US$1M revenue incl. clients/employer; excludes API/hosted) | Rejected (all 3 modern prompts blocked by safety filter; old release non-commercial) |

**Why Qwen-Image 2.1 Base**: the only S-tier model — best detail, structure and cross-seed identity consistency across all three subjects; already validated on 16:9 landscape keyframes in an earlier 4K MV; pure text conditioning works (`images={}`), with negative prompts excluding people and text to keep all 24 shots landscape-only; 32.1–36.4 s per 1920×1088 image, only 17% of total machine time. **Cost**: Research License — not usable in a commercial cut.

### 2) Video models: 4 models, same keyframe, same prompt, ~5 s clips

Conditions: the same 1344×768 keyframe, same prompt, one clip of ~5 s each, run sequentially on the same machine; timings include the full ComfyUI pipeline (decode + save).

| Model | Config / resolution / fps | Time | Native audio | Licence gist | Verdict |
|---|---|---:|---|---|---|
| **LTX-2.5 22B** | NVFP4 + latent ×2, 1344×768, 121 frames @24 fps | **92.5 s** | Yes | LTX-2.x Community: free commercial if annual revenue (incl. affiliates) < US$10M, subject to Attachment A; ≥ US$10M needs paid agreement | ✅ **Chosen**: clearest face, natural push-in, richest motion, best speed/quality |
| Wan2.2 I2V 14B | fp8 high/low + 4-step SekoV1 LoRA, 832×480, 81 frames @16 fps | 111.5 s | No | **Base Apache-2.0** (zero-threshold commercial); third-party LoRA must be checked separately | Backup for the zero-threshold commercial route; lower spec, soft face, no native audio, still slower than LTX |
| FastH3 8-step v2 | int8, 1344×768, 124 frames @24 fps | 214.3 s | Yes | MiniMax H3 Community: excludes EU/UK/US/KR; annual revenue < US$20M; UI label “MiniMax H3” | Not used: slightly more motion but late face drift, no speed advantage |
| MiniMax H3 FL2VA | NVFP4 + 4-step turbo LoRA, 1344×768, 124 frames @24 fps | 220.4 s | Yes | Same MiniMax H3 Community terms | Not used: stable but very static; ~2.4× LTX time |

**4K stress test**: native direct 4K (3840×2176, 49 frames, 8 steps) 502.1 s; two-stage 4K (1080p base → latent ×2 → 3-step refine) 290.8 s — **42% faster** and sharper; 3 s of 4K took 506.3 s, peak VRAM 23.6 GB (no OOM). Song 01 stayed at 1080p. Not benchmarked: HunyuanVideo 1.5 720p I2V installed but not run on the same prompt; Wan Animate 2 needs pose/reference video and does not fit single-keyframe I2V.

### 3) Music models: 4 instrumental + 3 vocal benchmarks, and why YuE2-3B won for this song

- **Round 1 — instrumentals (30 s, same prompt, seed 20261220)**: MiniMax Music 3 (community, annual revenue < US$20M, UI label “MiniMax-Music3”), ACE Music V1 Flash (community, annual revenue < US$500k, UI label “ACE Music” + link to official site, no music-generation service), Stable Audio 3 Medium (Stability community, annual revenue < US$1M + commercial registration + attribution; T5Gemma encoder subject to Gemma Terms), ACE-Step 1.5 XL Turbo (**MIT**, zero-threshold).
- **Round 2 — vocals (same lyrics, ~1 min, 72 BPM A minor)**: MiniMax Music 3 (59.99 s, vocals enter ~0:17, slow burn), ACE Music V1 Flash (59.96 s, vocals enter ~0:15, clear front female voice), ACE-Step 1.5 XL Turbo (60.00 s, vocals start immediately, tightest; seed changed because a 26 s intro left the 60 s clip unfinished; **MIT is the most permissive**). All three passed local ASR for all 7 lyric lines.
- **Why YuE2-3B for the final song**: ① structural control — `YuE2GenerateABC` writes an ABC score (key/tempo/sections), then `YuE2GenerateMusic` in full mode renders a **~1:50–2:00 full song**, not a 60 s clip; ② batch + quantitative screening — 3 seeds per song, then faster-whisper small for per-line LCS, coverage, first/last word timing, LUFS and true peak; ③ obeys “guitar folk + clear Chinese diction + short intro” well: vocals start at 8.98 s, end at 109.54 s; ④ fully local in the same ComfyUI host as the visuals.
- **Trade-offs and limits**: YuE2 is not the “commercial-safe benchmark champion” — it was chosen on another axis (specified by the five-song folk project, continuing the previous MV’s choice). Its weights are **CC BY-NC 4.0 + Individual Creator Permission**: individual creators may monetise outputs; **companies/commercial entities need a separate commercial licence**. Also ACE-Step 1.5 XL Turbo has only been tested on 30 s instrumental and ~60 s vocal clips — **not yet a full 1.5–2 min song**; its planner/embedding (Qwen3-1.7B / Qwen3-Embedding-0.6B) are Apache-2.0.

**Song 01 seed selection**: all three candidates `20262001 / 20262002 / 20262003` are kept in [`assets/audio/candidates_song01/`](songs/01-shanfeng-mv/assets/audio/candidates_song01/). Seed `20262001` won: ASR average `0.716`, lyric coverage `0.833`, length 111.44 s, raw loudness −14.53 LUFS / −0.51 dBTP; after −1.47 dB mastering gain, the master is −16.00 LUFS / −1.98 dBTP / LRA 6.8 (FLAC).

### 4) Subtitles & assembly: why a custom per-frame engine

No model here — a custom **Pillow + NumPy per-frame subtitle engine** (`reproduce/overlay_engine.py`, MIT) supports per-character/per-line timing, outline/shadow/translucent plates, tracking, eased in/out animation, hand-drawn icons and particles. Compared with ffmpeg `drawtext` / ASS at 6 sample timestamps, MAE is 1.3–2.1/255, confirming pixel-level consistency. Compositing + H.264/AAC encode took 243.1 s. See [docs/06](songs/01-shanfeng-mv/docs/06-subtitles-overlay.md).

---

## Licensing and commercial verdict <a name="licenses"></a>

> The two root READMEs are provided under **CC BY 4.0** (attribute `local-ai-lyrics-song-music-mv-pipeline contributors` and link this repo). **Each `songs/<id>-<slug>/` folder has its own licence**: for song 01, code is MIT ([LICENSE](songs/01-shanfeng-mv/LICENSE)) and content is CC BY-NC 4.0 ([LICENSE-CONTENT.md](songs/01-shanfeng-mv/LICENSE-CONTENT.md)). Future songs with a fully commercial stack may declare a new licence in their own folder, but **must not mix in song 01’s NC assets**.

### Can the current song 01 cut be used commercially?

**No, not directly.** MIT covers only the reproduction scripts and does not change content or model licences. At least four layers stack against commercial use:

1. **Song-folder content licence CC BY-NC 4.0**: lyrics, prompts, docs, images, audio, video, logs and data are released under CC BY-NC 4.0 — non-commercial sharing/adaptation only (attribution + indicate changes + no extra restrictions; no ShareAlike, and not a commercial licence).
2. **Keyframes — Qwen-Image 2.1 Base / VAE: Qwen Research License** — research/evaluation and other non-commercial use only; the Apache-2.0 Qwen3-VL text encoder does not lift the main model’s restriction.
3. **Fonts**: subtitles use `simkai.ttf`, `msyh.ttc`, `msyhbd.ttc` (Windows system fonts). They are not committed and cannot simply be redistributed in or cleared for a commercial release; re-render subtitles with **Noto Serif/Sans CJK or LXGW WenKai (OFL 1.1)**.
4. **YuE2 and LTX-2.5 conditions differ**: YuE2’s Individual Creator Permission covers **individual creators only** (publish/sell/licence/monetise outputs); **companies/commercial entities need a commercial licence first**. LTX-2.5 (with Gemma4 proj / VAEs / upscaler) is under LTX-2.x Community License: free commercial use including outputs if annual revenue incl. affiliates < US$10M, subject to Attachment A (public machine-generation disclosure; no competing product; no training competing/other models; no bypassing safety/watermarks); ≥ US$10M requires a paid agreement. Gemma 4 base is Apache-2.0.

### Per-part licence quick reference

| Part | Used in song 01 | Licence | Commercial? |
|---|---|---|---|
| Reproduction scripts (`reproduce/`, `overlay_engine.py`, etc.) | Original Python / PowerShell / bash | **MIT** | ✅ Yes; keep copyright + licence notice |
| Lyrics, prompts, docs, storyboard, keyframes, audio, final video, data & records | Song 01 folder content | **CC BY-NC 4.0** | ❌ Non-commercial only; non-commercial reuse needs attribution + change note |
| Music | YuE2-3B INT8 (3 candidates → 1 + mastering) | CC BY-NC 4.0 + Individual Creator Permission | Individual creators may commercialise newly made outputs; companies need a YuE2 commercial licence |
| Keyframes | Qwen-Image 2.1 Base + Qwen3-VL 8B + Qwen VAE | Research License (main/VAE); Qwen3-VL upstream Apache-2.0 | ❌ Existing keyframes not commercial; swap to Apache-2.0 image models for the next song |
| Video shots | LTX-2.5 22B + Gemma 4 12B + Video VAE + Upscaler (Audio VAE unused in final) | LTX-2.x Community License; Gemma 4 base Apache-2.0 | ⚠️ Free commercial incl. outputs if annual revenue incl. affiliates < US$10M, subject to Attachment A; ≥ US$10M paid agreement |
| Subtitle fonts | `simkai.ttf` / `msyh.ttc` / `msyhbd.ttc` | Windows system fonts (not committed) | ❌ Do not redistribute in a commercial cut; re-render with OFL fonts |
| Tools (ComfyUI / ffmpeg / Python / PyTorch / Pillow / NumPy / faster-whisper etc.) | Invoked locally as tools | GPL-3.0 / GPLv3 / PSF-2.0 / BSD-3-Clause / HPND / BSD-3-Clause / MIT etc. | Tools do not change output licensing; redistributing tool binaries requires their own compliance (ffmpeg GPLv3, ComfyUI GPL-3.0) |

> Full item-by-item inventory (9 production weights + candidate pools + tools + fonts + content + output licence chain + 9-step licence gate checklist + official source links): [docs/13-license-inventory.md](songs/01-shanfeng-mv/docs/13-license-inventory.md); compliance notes and risk list: [docs/09](songs/01-shanfeng-mv/docs/09-licenses-and-compliance.md); machine-readable copy: [`data/license_inventory.json`](songs/01-shanfeng-mv/data/license_inventory.json). This is a documented review as of 2026-12-27, not legal advice; confirm the latest official terms and consult counsel before commercial release.

### Next song: three possible routes

- **🟢 Zero-threshold, fully free commercial route (recommended for song 02)**: **ACE-Step 1.5 XL Turbo (MIT)** for music → **MOSS Image-SFT / SenseNova U1.6 / Z-Image Turbo (all Apache-2.0)** for keyframes → **Wan2.2 I2V 14B (base Apache-2.0; third-party LoRA checked separately)** for image-to-video → **Noto Serif/Sans CJK or LXGW WenKai (OFL 1.1)** for subtitles → **MIT scripts**. Costs: ACE-Step has not yet been tested on a full 1.5–2 min song; Wan2.2 is 832×480@16 fps, soft faces, no native audio and slower — re-tune and benchmark for the new song.
- **🟡 Individual creator, conditional free commercial route**: keep original lyrics + YuE2 music (Individual Creator Permission allows individual commercial outputs) → swap keyframes to Apache-2.0 models → swap fonts to OFL → use LTX-2.5 (annual revenue incl. affiliates < US$10M + Attachment A) or Wan2.2 for video. **Do not reuse song 01’s NC keyframes, docs or cut**; generate a fresh set. If released as a company/commercial entity, YuE2 still needs a separate commercial licence.
- **🔴 Companies / commercial entities**: do not use the existing song 01 cut; take the zero-threshold route (ACE-Step + Apache-2.0 images + Wan2.2) or secure YuE2 / LTX-2.5 (if revenue ≥ US$10M) commercial terms individually. Thresholds and labelling duties for other conditional models (MiniMax Music 3, ACE Music V1 Flash, Stable Audio 3 Medium, FLUX.3 Klein, Krea 2 Turbo, MiniMax H3 family, etc.) are itemised in [docs/13](songs/01-shanfeng-mv/docs/13-license-inventory.md).

**Where to change models**: follow the table in [docs/13 §4.4](songs/01-shanfeng-mv/docs/13-license-inventory.md) — music in `reproduce/01_gen_song_yue2.py`; keyframes in `reproduce/04_gen_keyframes.py` + `data/model_manifest.json`; video in `reproduce/05_gen_shots.py`; fonts via `SIMKAI_FONT` / `MSYH_FONT` / `MSYHBD_FONT` (plus weight/font paths in `reproduce/config.py`); licence records in `data/license_inventory.json` and `docs/13`. Keep downstream steps 06–09 untouched where possible; rerun `reproduce/00→09` and update that folder’s `data/license_inventory.json` and `docs/13`. Details: [docs/13 §4.4](songs/01-shanfeng-mv/docs/13-license-inventory.md).

---

## Reproduce “Shanfeng Paoguo De Difang”

Full steps, 9-weight checklist, expected outputs and troubleshooting: [docs/08-reproduce-step-by-step.md](songs/01-shanfeng-mv/docs/08-reproduce-step-by-step.md); one-page overview: [songs/01-shanfeng-mv/README.en.md](songs/01-shanfeng-mv/README.en.md).

```powershell
# 1) Enter song 01's pipeline folder (from the repo root)
cd songs\01-shanfeng-mv

# 2) Prepare the 9 ComfyUI weights (~54.2 GiB) under the folders in data/model_manifest.json
#    ComfyUI must be running at 127.0.0.1:8188; Python deps:
python -m pip install -r reproduce\requirements.txt

# 3) Run step by step (00→09), or use the one-shot runner
python reproduce\00_preflight.py
python reproduce\01_gen_song_yue2.py
python reproduce\02_check_song_asr.py
python reproduce\03_master_song.py
python reproduce\04_gen_keyframes.py
python reproduce\05_gen_shots.py
python reproduce\06_build_base.py
python reproduce\07_composite_final.py
python reproduce\08_make_deliverables.py
python reproduce\09_verify_final.py

# Or one-shot (GPU steps 01/04/05 need local ComfyUI online; 02/03/06/07/08/09 are CPU-only)
.\reproduce\run_all.ps1      # Linux/macOS/WSL: bash reproduce/run_all.sh
```

> `reproduce/` targets the original 1080p chain and **does not** treat the committed 720p preview as the 1080p master. Its self-test output is 252,892,526 bytes with SHA-256 `10d5ca20…46a8f8`, matching `data/original_outputs.sha256`.

---

## Adding the next song

1. Create `songs/02-<short-slug>/`, copy song 01’s skeleton (`docs/`, `data/`, `records/`, `reproduce/`, `README.md`, `LICENSE*`), clear song-01-specific content, and rename the slug/paths.
2. Write original lyrics and the shot concept into `data/`; run a small same-prompt/same-seed benchmark of candidate models and store results under `records/selection/`; write the selection rationale and licence decision into `docs/02`.
3. Prepare weights for the chosen **commercial route**: zero-threshold route prefers ACE-Step 1.5 XL Turbo + Apache-2.0 image models + Wan2.2 + OFL fonts; if keeping YuE2 / LTX / Qwen-Image, document entity/revenue conditions in that folder.
4. Run `reproduce/00→09`, generate the new song’s `assets/` (cover, 720p preview, keyframe JPGs, audio, storyboard overview), `records/` and verification hashes; keep the original 1080p large files locally and distribute via GitHub Releases / Git LFS.
5. Write the new song’s own `README.md` (detail page must offer watch/listen links and the full walkthrough), `LICENSE-CONTENT.md`, `docs/13` and `data/license_inventory.json`; **never reuse song 01’s NC images/video/audio/docs**.
6. Add a row to both root READMEs’ song tables and update the model/licence summary if the new song uses new models or licences. The root always keeps exactly two READMEs + the single `songs/` directory.

---

## Citation & acknowledgements

- Cite song 01 with [CITATION.cff](songs/01-shanfeng-mv/CITATION.cff) (CFF 1.2.0; placeholder author `local-ai-lyrics-song-music-mv-pipeline contributors`, replace inside that folder if you publish under a real identity).
- All paths, logs and records are sanitised; no stock photos, sample music, real-person likenesses or third-party icon packs were used. Lyrics and shots are original local-model outputs, and diagrams are hand-drawn SVG / Pillow icons.
- This is not an “AI one-click video” wrapper but a **verifiable engineering record**: why each model was chosen, why each parameter was set that way, and where every licence boundary sits are all documented in the song folder’s `docs/`, `data/` and `records/`.