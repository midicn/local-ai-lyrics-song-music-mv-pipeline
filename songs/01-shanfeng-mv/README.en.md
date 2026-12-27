# Shanfeng Paoguo De Difang — Fully Local AI Folk MV Pipeline

> 🏠 **Umbrella repo home**: [中文首页](../../README.md) · [English homepage](../../README.en.md) · [Song 01 full Chinese walkthrough](README.md)
> You are viewing song **01** (`songs/01-shanfeng-mv/`) in the series repository.

> A 111.458-second, 1920×1080, 24 fps landscape-only Chinese folk music video — from 18 lines of original lyrics to the final MP4 — made entirely on one local RTX 5090 Laptop (24 GB) with **no online models, no cloud APIs and no stock assets**.

This song folder is not just the finished video. It opens up the whole pipeline: **every step, every model, every parameter, every selection benchmark, every prompt, every seed and every generation log**, so you can reproduce it or adapt it to your own song and scenery.

> 📖 **Language note**: The detailed documentation is written in Chinese. This page is an English quick tour; every link below points to the full Chinese docs (with diagrams, tables and code blocks that are readable across languages).

![Cover](assets/preview/cover.jpg)

**Watch / listen first**: [▶ 720p preview (21 MB, full audio + subtitles)](assets/preview/preview_720p.mp4) · [🎵 Final master FLAC](assets/audio/song01_final.flac) · [🎞 24-shot storyboard](assets/preview/storyboard_24.jpg) · [🖼 20 frames from the final video](assets/preview/final_frames_20.jpg)

| Final video spec | Measured value |
|---|---|
| Picture | 1920×1080 (16:9) · 24 fps · 2675 frames · 111.458 s (1:51.46) |
| Video codec | H.264 High · yuv420p · ~17.95 Mbps (libx264 preset slow · CRF 15) |
| Audio | AAC-LC · 48 kHz stereo · 192 kbps · **−16.0 LUFS** · true peak −1.9 dBTP · LRA 6.5 LU |
| Original 1080p file | 252,892,526 bytes (241.2 MiB) · SHA-256 `10d5ca20523a0874b5c47058d5511ff08d0fab24ea369a8f79ecaec7a546a8f8` |
| In this repo | 720p preview + 24 keyframe JPGs + audio + all scripts / prompts / logs / records. The 241 MiB original and the 24 raw shots are not committed (they exceed GitHub limits); see [docs/12](docs/12-publish-to-github.md) |

All paths in audio/image/log records are de-identified. `data/original_outputs.sha256` lists SHA-256 hashes for 53 original artifacts (24 PNG keyframes, 24 LTX shots, base timeline, final video, FLAC/MP3 masters, raw selected candidate).

---

## Pipeline at a glance

![Pipeline overview](assets/diagrams/pipeline_overview.svg)

```
original 18-line lyrics + ABC-ready song brief
        │
        ▼
① YuE2-3B INT8 (local, ComfyUI)          3 candidate seeds → 111.44 s song
        │
        ▼
② faster-whisper small (local CPU)       word timestamps + lyric coverage / LCS selection → seed 20262001
        │
        ▼
③ hour-long timeline design              24 landscape shots mapped onto 18 lyric lines
        │
        ▼
④ Qwen-Image 2.1 Base INT8              24 keyframes, 1920×1088, 25 steps, pure text-to-image
        │
        ▼
⑤ LTX-2.5 22B distilled NVFP4           24 clips: 960×544 (8 steps) → latent ×2 → 1920×1088 (3 steps)
        │
        ▼
⑥ ffmpeg                                  crop 4 px top/bottom → 1920×1080, exact frame trim, concat
        │
        ▼
⑦ Python + Pillow + NumPy overlay        per-frame title, word-by-word lyrics, particles + ffmpeg H.264/AAC
        │
        ▼
⑧ 08 deliverables + 09 independent verifier
```

**Measured runtime on the reference machine (RTX 5090 Laptop 24 GB, Windows, ComfyUI 0.49.1)**

| Stage | Model / tool | Time | Share |
|---|---|---:|---:|
| 24 keyframes (1920×1088, 25 steps) | Qwen-Image 2.1 Base INT8 | **800.5 s ≈ 13.3 min** | 17% |
| 24 shots (960×544 → 1920×1088) | LTX-2.5 22B distilled NVFP4 | **3619.1 s ≈ 60.3 min** | 77% |
| Crop / exact frame trim / concat | ffmpeg | 34.9 s | 0.7% |
| Per-frame subtitle compositing + encode | Python/PIL + ffmpeg | **243.1 s ≈ 4.05 min** | 5% |
| QA sheets / ebur128 verification | PIL + ffmpeg | tens of seconds | 0.6% |
| **Total (04→09)** | | **≈ 78 min** | 100% |

Single-song generation takes ~36 s per seed. A full from-scratch run (01→09) is ≈ 80 min. A CPU-only re-render of the final video from an existing `base_timeline.mp4` (07→09) takes ~4 min and — on the reference machine with the same inputs, fonts and ffmpeg build — reproduces the original MP4 **byte for byte** (`221.2 s`, same SHA-256, verified 2026-12-27).

---

## Models and why they were chosen

Selection was based on a day of benchmark runs on 2026-12-16, not on hype. Full reports live in [`records/selection/`](records/selection/) and are summarised in [docs/02](docs/02-model-selection.md).

| Stage | Final choice | Key settings | Why it won | License note |
|---|---|---|---|---|
| 🎵 Song + vocals | **YuE2-3B INT8** (3.69 GiB) | full mode: ABC score → music + vocals; 32 steps dpm_2/sgm_uniform; cfg 1.0; 3 seeds → pick 1 via ASR | Supports style + lyrics → ~1 min 50 s full songs with verse/chorus structure, and allows quantitative selection (line-level LCS, coverage, first/last word time, LUFS/true peak). Three commercial-friendly models were compared only as alternatives | CC BY-NC 4.0 **plus Individual Creator Permission (2026-09-16)**: individual creators may monetise outputs; companies need a commercial licence |
| 🖼 Keyframes | **Qwen-Image 2.1 Base INT8** (6.76 GiB) + Qwen3-VL 8B INT8 + VAE BF16 | pure text-to-image (`images={}`); 1920×1088; 25 steps; euler/simple; cfg 1.0; seed `202618200 + (shot−1)` | 11 image models × 3 subjects × 3 seeds = 99 images. Qwen-Image 2.1 Base was the only S-tier model (detail, texture, cross-seed consistency); 13.6 s/image in the 1024² benchmark; Turbo (5.3 s) was the speed pick | **Qwen Research License** (non-commercial research/evaluation only); Qwen3-VL upstream is Apache-2.0 |
| 🎬 Video shots | **LTX-2.5 22B distilled NVFP4** (17.44 GiB) + Gemma 4 12B INT8 + Video/Audio VAE + Latent Upscaler ×2 | first-frame conditioning; Stage A 960×544 8 steps → latent ×2 → Stage B 1920×1088 3 steps; 24 fps; `gen_len = 8n+1`; seeds `202618300 + shot×7` (refine +1) | 4 video models on the same keyframe/prompt (~5 s): LTX 92.5 s vs MiniMax H3 220.4 s, FastH3 214.3 s, Wan2.2 111.5 s; only LTX offers latent ×2 refinement to 1080p+. A separate 4K test showed two-stage 4K is 42% faster than direct 4K (not used for this MV) | LTX-2.x Community License (free commercial under US$10M revenue, with conditions); **Gemma 4 is Apache-2.0** |
| ✍️ Subtitles & graphics | **Custom `overlay_engine.py`** (Python + Pillow + NumPy) | per-frame RGBA compositing: 7-letter title animation, word-by-word 18-line lyrics, gold hand-drawn underlines, 13 line-art icons, 30 dust motes + 11 petals + wind streaks, end card | Off-the-shelf ASS cannot do elastic per-character entry, gradient outlines/glows, hand-drawn underlines or icon/particle systems. Six sampled frames match the original final video within 1.3–2.1/255 MAE | Code MIT; Windows fonts not redistributed (KaiTi / Microsoft YaHei); replace with OFL fonts for commercial editions |
| 🔧 Assembly | **ffmpeg 9.0.2** | crop 4 px top/bottom; libx264 slow CRF 15 High@L4.2; AAC 192k 48 kHz; 0.70 s fade-in / 0.46 s fade-out | — | Local gyan.dev build is GPLv3; output is not GPL-encumbered, redistributing the binary requires GPL compliance |

> **Full licence reference (checked 2026-12-27)**: every weight/tool/font, the output-licence chain, revenue/territory/attribution conditions, and a **fully free-commercial** model stack for the next project live in **[docs/13-license-inventory.md](docs/13-license-inventory.md)** and [`data/license_inventory.json`](data/license_inventory.json) (Chinese).

**9 weight files** (not included; see `data/model_manifest.json` for exact names, sizes and SHA-256):

| # | File | ComfyUI subdir | Used by |
|---|---|---|---|
| 1 | `yue2_3b_int8_convrot.safetensors` | `models/checkpoints/` | 01 song |
| 2 | `qwen_image_2.1_int8_convrot.safetensors` | `models/diffusion_models/` | 04 keyframes |
| 3 | `qwen3vl_8b_int8_convrot.safetensors` | `models/text_encoders/` | 04 text encoder |
| 4 | `qwen_image_2.1_vae_bf16.safetensors` | `models/vae/` | 04 VAE |
| 5 | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors` | `models/diffusion_models/` | 05 LTX backbone |
| 6 | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` | `models/text_encoders/` | 05 text encoder |
| 7 | `ltx-2.5-video-vae-bf16.safetensors` | `models/vae/` | 05 video VAE |
| 8 | `ltx-2.5-audio-vae-bf16.safetensors` | `models/vae/` | 05 audio VAE |
| 9 | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | `models/latent_upscale_models/` | 05 ×2 upscaler |

---

## Reproduce it

**Requirements**: Windows 10/11 (reference), NVIDIA GPU with 24 GB VRAM (RTX 5090 Laptop verified; NVFP4 support required for step 05), Python 3.10+ (3.13 tested), ComfyUI 0.49.1 with built-in nodes, ffmpeg 9.0.2 (system PATH or `imageio-ffmpeg`), Pillow, NumPy. faster-whisper + a `small` model cache only for step 02.

Four routes (details and every command in [docs/08](docs/08-reproduce-step-by-step.md)):

| Route | What you do | Needs | Time |
|---|---|---|---|
| **A · Look only** | Open the 720p preview, keyframes, audio and docs | Nothing | 0 |
| **B · Reuse song, rebuild visuals** (recommended) | Repo ships the master FLAC and ASR word timestamps; run `00 → 04 → 05 → 06 → 07 → 08 → 09` | ComfyUI + 7 visual weights | ≈ 78 min |
| **C · From scratch** | Add YuE2-3B; run `00 → 01 → 02 → 03 → 04 → … → 09` | All 9 weights | ≈ 80 min |
| **D · CPU re-render / verify** | Bring your own `base_timeline.mp4`; run `07 → 08 → 09`, or only `09` to verify an MP4 | ffmpeg + Pillow + NumPy + KaiTi/YaHei fonts; **no GPU, no ComfyUI** | ~4 min |

```bash
# 0) Install Python deps and check environment (weights check is a warning, not fatal)
python -m pip install -r reproduce/requirements.txt
python reproduce/00_preflight.py                # prints READY

# Route B: reuse the shipped master + ASR timestamps, rebuild video from keyframes
python reproduce/04_gen_keyframes.py            # 24 PNG keyframes, ~13.3 min
python reproduce/05_gen_shots.py               # 24 LTX clips, ~60.3 min
python reproduce/06_build_base.py              # crop + exact trim + concat, ~35 s
python reproduce/07_composite_final.py         # subtitles + encode, ~4 min
python reproduce/08_make_deliverables.py
python reproduce/09_verify_final.py            # expects ALL_OK

# Route C: also regenerate the song first (3 seeds → 02 ASR → 03 mastering)
python reproduce/01_gen_song_yue2.py
python reproduce/02_check_song_asr.py
python reproduce/03_master_song.py

# Or use the wrappers
./reproduce/run_all.ps1 -Steps "04,05,06,07,08,09"
./reproduce/run_all.sh 04 05 06 07 08 09
```

Configuration via environment variables (`COMFYUI_URL`, `COMFYUI_DIR`, `FFMPEG`, `SIMKAI_FONT`, `MSYH_FONT`, `MSYHBD_FONT`, `SHANFENG_OUTPUTS`, `ASR_MODEL_ROOT`, `ASR_PKGS`) or by copying `reproduce/config.example.json` to `reproduce/config.local.json`. Path resolution details: [docs/08 §2.3](docs/08-reproduce-step-by-step.md).

**What "reproduced" means** ([docs/07 §6](docs/07-assembly-and-qc.md), [docs/11](docs/11-faq-troubleshooting.md)):

- `09_verify_final.py` checks 7 properties: H.264 MP4, 1920×1080, 24 fps, AAC audio, exactly 2675 frames, |integrated loudness + 16.0| ≤ 0.6 LU, true peak ≤ −1.0 dBTP. All true = success, on any font/ffmpeg/GPU;
- Byte-identical output (`matches_reference_sha256: true`) additionally needs the same `base_timeline.mp4`, the same master FLAC (`5d314dc2…4b034b`), `records/music/asr_s01_seed20262001.json`, original Windows `simkai.ttf`/`msyh.ttc`, and ffmpeg 9.0.2. This was achieved on 2026-12-27 via route D.

---

## What has been verified (2026-12-27 packaging self-test)

| Check | Result |
|---|---|
| All reproduction scripts compile | `py_compile` passed |
| `00_preflight.py` | `READY`; all 9 weights found on the reference machine with matching hashes (ComfyUI offline only a WARN) |
| `02_check_song_asr.py` on the master FLAC | passed: avg 0.714, coverage 0.722, −16.0 LUFS / −1.98 dBTP (expected slight difference vs raw-candidate 0.716 / 0.833; subtitles always use the shipped original ASR JSON) |
| `03_master_song.py` on the raw candidate FLAC | gain −1.47 dB; output FLAC SHA-256 `5d314dc264a9602a2e3fcd0c3f0389b2509678a484cdb4f5b690ffcbce4b034b`, identical to the shipped master |
| `overlay_engine.py` smoke test | 6 sampled frames vs original final: MAE 1.28–2.08 / 255 |
| `07 → 08 → 09` end-to-end with original base/PNG/master (hard-linked, no copies) | 07: 221.2 s (12.1 fps); 08: `DONE size=252892526 frames=2675`; 09: `ALL_OK`, `matches_reference_sha256=true`; final MP4 **byte-identical** to 2026-12-17 original (252,892,526 bytes, SHA-256 `10d5ca20…46a8f8`) |
| `01 / 04 / 05` | **Not re-run** during packaging (ComfyUI was not running). Parameters, prompts, seeds and timings come from the original 2026-12-17 runs; logs are in `records/mv/` and `records/music/`. The preflight checked the 9 weights. |

Structured record: [`records/verification/selftest_20261227.json`](records/verification/selftest_20261227.json).

---

## Song folder map

```
songs/01-shanfeng-mv/                ← location inside the umbrella repo
├─ README.md · README.en.md          ← song 01 detail page (Chinese) + this English quick tour
├─ LICENSE (MIT, code) · LICENSE-CONTENT.md (CC BY-NC 4.0, content + third-party licences)
├─ CITATION.cff · PUBLISHING.md
├─ docs/                             ← 13 detailed documents (Chinese)
│   ├─ 01-overview.md                 story, specs, 90-minute time ledger, design choices
│   ├─ 02-model-selection.md          all benchmark tables & selection rationale
│   ├─ 03-music-yue2.md               lyrics, 18 candidates, ASR selection, mastering
│   ├─ 04-keyframes-qwen-image.md     8-node workflow, style, all 24 scene prompts, timings
│   ├─ 05-video-ltx25.md              30-node two-stage workflow, sigmas, all 24 motion prompts
│   ├─ 06-subtitles-overlay.md        subtitle engine: layout, easing, colours, icons, particles
│   ├─ 07-assembly-and-qc.md          crop/trim/concat, encoding, QC, byte-identical proof
│   ├─ 08-reproduce-step-by-step.md   environment, 9 weights, commands, expected outputs
│   ├─ 09-licenses-and-compliance.md  licences, AI-labeling, commercial alternatives
│   ├─ 10-records-and-provenance.md   evidence chain, records index, de-identification, timeline
│   ├─ 11-faq-troubleshooting.md      FAQ + expanded troubleshooting by stage
│   ├─ 12-publish-to-github.md        publishing, big-file strategy, Release upload, post-publish checklist
│   └─ 13-license-inventory.md        2026-12-27 full licence register, output chain, free-commercial stack guide
├─ reproduce/                        ← portable scripts 00_preflight … 09_verify_final + overlay_engine
├─ data/                             ← shotlist.json (24 shots, 18 lyrics, all prompts/seeds), song01.json,
│                                      model_manifest.json, selection_candidates.json, original_outputs.sha256
├─ records/                          ← de-identified raw logs & records
│   ├─ mv/  music/  selection/  original_notes/  verification/
└─ assets/
    ├─ preview/                      ← 720p preview, cover, storyboard, frame sheets, GIFs
    ├─ diagrams/                     ← 3 SVG diagrams (pipeline, LTX two-stage, 24-shot timeline)
    ├─ keyframes_jpg/                ← 24 keyframes (JPG copies of the original PNGs)
    ├─ qa/                           ← keyframe contact sheets & shot strips
    └─ audio/                        ← final master FLAC/MP3, 3 s01 candidates, other 4 songs (MP3)
```

**Docs index** (all Chinese, with English terms/tables where useful):
[01 Overview](docs/01-overview.md) · [02 Model selection](docs/02-model-selection.md) · [03 Music / YuE2](docs/03-music-yue2.md) · [04 Keyframes / Qwen-Image](docs/04-keyframes-qwen-image.md) · [05 Video / LTX-2.5](docs/05-video-ltx25.md) · [06 Subtitles / overlay](docs/06-subtitles-overlay.md) · [07 Assembly & QC](docs/07-assembly-and-qc.md) · [08 Reproduce step by step](docs/08-reproduce-step-by-step.md) · [09 Licences](docs/09-licenses-and-compliance.md) · [10 Records & provenance](docs/10-records-and-provenance.md) · [11 FAQ & troubleshooting](docs/11-faq-troubleshooting.md) · [12 Publish to GitHub](docs/12-publish-to-github.md) · [13 Licence inventory & free-commercial guide](docs/13-license-inventory.md)

---

## Honest limitations

- 1080p only; no 4K upscale for the final video (a 4K LTX test exists, see docs/02 & docs/05);
- LTX scenery motion is gentle (push/pull/pan/zoom and subtle natural movement); no fast action shots;
- YuE2-3B occasionally blurs Chinese consonants; the on-screen text uses the original lyrics while timing uses ASR word timestamps;
- The licence combination of this repository release is **non-commercial**: content is CC BY-NC 4.0; Qwen-Image 2.1 keyframes are under the Qwen Research License (non-commercial research/evaluation only); LTX-2.5 is under the conditional LTX-2.x Community Licence; YuE2 has separate rules for individual creators vs companies. Read [docs/09](docs/09-licenses-and-compliance.md) and [docs/13](docs/13-license-inventory.md) before any commercial use;
- `01/04/05` were not re-run during packaging (no ComfyUI session); see the verification table above.

---

## License & credits

**Short answer: this repository release is NOT free for commercial use.** It is published under **CC BY-NC 4.0** as a whole, and the stack has four blockers: (1) the repository's own content licence is CC BY-NC 4.0; (2) the keyframes come from Qwen-Image 2.1, which is **Qwen Research License — research/evaluation only, no commercial use**; (3) subtitles were rendered with proprietary Windows fonts; (4) LTX-2.5 is a conditional community licence (free commercial under US$10M annual revenue, with conditions) and YuE2's **Individual Creator Permission (2026-09-16)** lets individual creators monetise outputs but companies still need a commercial licence. Free use is limited to non-commercial purposes with attribution. Full part-by-part table, output-licence chain, verified conditions and a **fully free-commercial (zero-threshold) model stack** for the next project: **[docs/13-license-inventory.md](docs/13-license-inventory.md)**, [LICENSE-CONTENT.md](LICENSE-CONTENT.md) §0/§6, [docs/09](docs/09-licenses-and-compliance.md) §0 and [`data/license_inventory.json`](data/license_inventory.json).

| Part | Rights / source | Licence in this repo | Commercial use? |
|---|---|---|---|
| Reproduction code (`reproduce/` scripts, runners, config templates) | Original code by the project authors | **MIT** ([LICENSE](LICENSE)) | ✅ Yes, keep the copyright & licence notice |
| Original lyrics, prompts, docs, diagrams, records | Original by the creator (copyright retained) | **CC BY-NC 4.0** as published here | ⚠️ Repo version is non-commercial only; the creator may separately license their own original lyrics/text |
| AI-generated outputs: song/vocals/master, keyframes, LTX shots, rendered subtitle pixels, final video, preview, GIFs, QA sheets | Model outputs + human selection, editing, compositing; still bound by upstream terms | **CC BY-NC 4.0** ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)) | 🚫 Not for this repository release (upstream terms apply separately) |
| 9 model weights (not included) | YuE2 / Qwen / LTX / Gemma publishers | Their own licences | YuE2: CC BY-NC 4.0 + Individual Creator Permission (individual outputs OK; companies need licence); Qwen-Image 2.1 / VAE: Qwen Research License (🔴 no commercial); Qwen3-VL 8B: upstream Apache-2.0; LTX-2.5: LTX-2.x Community Licence (free commercial under US$10M revenue, with conditions); Gemma 4: Apache-2.0 (LTX-packaged projector under LTX terms) |
| Windows fonts `simkai.ttf`, `msyh.ttc`, `msyhbd.ttc` (not included) | Microsoft / Zhongyi | Windows system font licence | Only rasterised glyph pixels appear in the MV; commercial editions should re-render with OFL fonts (Noto CJK / LXGW WenKai); never redistribute font files |
| Tools (ComfyUI, PyTorch, ffmpeg, Pillow, NumPy, faster-whisper, imageio-ffmpeg) | Their respective projects | Their own licences (not bundled): ComfyUI **GPL-3.0**; PyTorch BSD-3; local ffmpeg build **GPLv3**; Pillow HPND; NumPy BSD-3; faster-whisper/Whisper MIT; imageio-ffmpeg BSD-2 | Normal use does not restrict the output; redistributing the ffmpeg binary requires GPLv3 compliance and distributing a modified ComfyUI requires GPL-3.0 compliance |
| Stock images / music / real persons / icon libraries | **None used** | — | ✅ Original lyrics, AI landscape scenes only, custom-drawn icons |
| **Final video (1080p and 720p preview)** | Mixed work: original lyrics + MIT code + AI audio/visuals + font rendering | **CC BY-NC 4.0** | ❌ **No commercial use for this repository release**; free only for non-commercial use with attribution |

- **Free, no permission needed (non-commercial)**: personal viewing, study, non-profit sharing, non-profit screenings/community events, technical write-ups, unpaid personal portfolio; reposting clips/screenshots with attribution and licence notice; non-commercial remixes with changes indicated.
- **Not allowed without permission**: ads, brand promotion, e-commerce listings, paid courses/membership, client work, commercial exhibitions/shows, selling or licensing the master/song/keyframes/shots, **platform ad-revenue sharing or creator monetisation**, brand deals, commercial lead-generation showcases, stripping attribution or AI disclosures.
- **CC BY-NC 4.0 has no ShareAlike clause**: adaptations need not use the same licence, but must stay non-commercial, credit the source and indicate changes. **Only the code is MIT** — the MV itself is not.
- **Fully free-commercial (zero-threshold) stack for the next project**: **ACE-Step 1.5 XL Turbo (MIT) + MOSS Image-SFT / SenseNova U1.6 / Z-Image Turbo (Apache-2.0) + Wan2.2 I2V 14B (Apache-2.0) + Noto CJK / LXGW WenKai (OFL 1.1) + MIT scripts**; see [docs/13 §4](docs/13-license-inventory.md).
- **Want to commercialise this MV?** Either (1) regenerate the Qwen-Image 2.1 keyframes with an Apache-2.0 image model and re-render with OFL fonts; individual creators may keep YuE2 music under the Individual Creator Permission, while companies must switch to ACE-Step or obtain a YuE2 commercial licence; LTX-2.5 can be used commercially under US$10M revenue subject to its conditions, otherwise switch to Wan2.2 or buy a licence; or (2) obtain Qwen/ YuE2 (company)/ LTX permissions and re-render fonts. Never mix old CC BY-NC assets into a commercial edition.
- **Ownership note**: copyright in original lyrics/text/code is not transferred; this repo only grants the licences above. Copyright protection for purely AI-generated outputs varies by jurisdiction, so the repo does not claim a full, freely sublicensable copyright in raw AI outputs. This is a licence summary (checked 2026-12-27), not legal advice; official terms prevail.

> This repository is the packaged, portable, de-identified version of the original 2026-12-17 project. Every number and claim can be cross-checked against `records/` and `data/`; when in doubt, the raw records take precedence. 中文读者请从 [README.md](README.md) 开始。