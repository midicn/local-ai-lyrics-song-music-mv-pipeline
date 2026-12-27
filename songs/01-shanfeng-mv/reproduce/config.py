# -*- coding: utf-8 -*-
"""Central configuration for the local-ai-lyrics-song-music-mv-pipeline reproduction scripts.

Priority: environment variables > reproduce/config.local.json > built-in defaults.

Environment variables
---------------------
SHANFENG_OUTPUTS   Output root (default: <repo>/outputs)
COMFYUI_URL        ComfyUI HTTP API (default: http://127.0.0.1:8188)
COMFYUI_DIR        ComfyUI install dir (default: C:\\comfyui; used for input/ and output/ sharing)
FFMPEG             ffmpeg executable (default: PATH, then imageio-ffmpeg binary)
SIMKAI_FONT        KaiTi-compatible TTF/TTC used for lyrics/title (default: C:\\Windows\\Fonts\\simkai.ttf)
MSYH_FONT          Microsoft YaHei-compatible font (default: C:\\Windows\\Fonts\\msyh.ttc)
MSYHBD_FONT        Bold variant (default: C:\\Windows\\Fonts\\msyhbd.ttc)
ASR_MODEL_ROOT     faster-whisper model cache/download dir (default: <repo>/models/asr)
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent

_LOCAL_FILE = HERE / "config.local.json"
_LOCAL = json.loads(_LOCAL_FILE.read_text(encoding="utf-8")) if _LOCAL_FILE.exists() else {}


def _setting(env_key: str, local_key: str, default: str) -> str:
    if os.environ.get(env_key):
        return os.environ[env_key]
    if _LOCAL.get(local_key):
        return str(_LOCAL[local_key])
    return default


def _first_file(candidates, env_key: str, local_key: str) -> str:
    if os.environ.get(env_key):
        return os.environ[env_key]
    if _LOCAL.get(local_key):
        return str(_LOCAL[local_key])
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return str(candidates[0])


# ---------- external services ----------
COMFYUI_URL = _setting("COMFYUI_URL", "comfyui_url", "http://127.0.0.1:8188").rstrip("/")
COMFYUI_DIR = Path(_setting("COMFYUI_DIR", "comfyui_dir", r"C:\comfyui")).expanduser()
COMFYUI_INPUT = COMFYUI_DIR / "input"
COMFYUI_OUTPUT = COMFYUI_DIR / "output"

# ---------- ffmpeg ----------
_ff_candidates = [
    _setting("FFMPEG", "ffmpeg", ""),
    shutil.which("ffmpeg") or "",
    r"C:\comfyui\venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe",
    str(COMFYUI_DIR / "venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v9.0.2.exe"),
    "/usr/bin/ffmpeg",
    "/usr/local/bin/ffmpeg",
]
FFMPEG = next((c for c in _ff_candidates if c and Path(c).exists()), _ff_candidates[0] or "ffmpeg")

# ---------- fonts (not bundled: Windows fonts are not redistributable) ----------
SIMKAI = _first_file(
    [r"C:\Windows\Fonts\simkai.ttf", "/usr/share/fonts/truetype/arphic/ukai.ttc",
     "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", "/System/Library/Fonts/Supplemental/Songti.ttc"],
    "SIMKAI_FONT", "simkai_font")
MSYH = _first_file(
    [r"C:\Windows\Fonts\msyh.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
     "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
     "/System/Library/Fonts/PingFang.ttc"],
    "MSYH_FONT", "msyh_font")
MSYHB = _first_file(
    [r"C:\Windows\Fonts\msyhbd.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
     "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
     "/System/Library/Fonts/PingFang.ttc"],
    "MSYHB_FONT", "msyhbd_font")

# ---------- repo paths ----------
DATA_DIR = REPO_ROOT / "data"
ASSETS_DIR = REPO_ROOT / "assets"
RECORDS_DIR = REPO_ROOT / "records"

# ---------- output tree (created on demand) ----------
OUTPUTS = Path(_setting("SHANFENG_OUTPUTS", "outputs_dir", str(REPO_ROOT / "outputs"))).expanduser().resolve()
MUSIC_DIR = OUTPUTS / "music"
AUDIO_DIR = OUTPUTS / "audio"
LYRICS_DIR = OUTPUTS / "lyrics"
KF_DIR = OUTPUTS / "keyframes"
SHOTS_DIR = OUTPUTS / "shots"
EDIT_DIR = OUTPUTS / "edit"
TRIM_DIR = EDIT_DIR / "trim"
FINAL_DIR = OUTPUTS / "final"
REC_DIR = OUTPUTS / "records"
QA_DIR = OUTPUTS / "qa"
ASR_MODEL_ROOT = Path(_setting("ASR_MODEL_ROOT", "asr_model_root", str(REPO_ROOT / "models" / "asr"))).expanduser()

# ---------- fixed project constants ----------
SONG_SLUG = "s01_seed20262001"           # the candidate chosen for the MV
SONG_TITLE = "山风跑过的地方"
FPS = 24
TOTAL_FRAMES = 2675


def _resolve_song_flac() -> Path:
    for p in (AUDIO_DIR / "01_山风跑过的地方.flac", ASSETS_DIR / "audio" / "song01_final.flac"):
        if p.exists():
            return p
    return AUDIO_DIR / "01_山风跑过的地方.flac"


def _resolve_asr_json() -> Path:
    for p in (REC_DIR / "asr_s01_seed20262001.json", RECORDS_DIR / "music" / "asr_s01_seed20262001.json"):
        if p.exists():
            return p
    return REC_DIR / "asr_s01_seed20262001.json"


SONG_FLAC = _resolve_song_flac()
ASR_JSON = _resolve_asr_json()


def ensure_dirs(*dirs: Path) -> None:
    if not dirs:
        dirs = (OUTPUTS, MUSIC_DIR, AUDIO_DIR, LYRICS_DIR, KF_DIR, SHOTS_DIR, EDIT_DIR, TRIM_DIR,
                FINAL_DIR, REC_DIR, QA_DIR)
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)


def require_file(path: Path | str, hint: str = "") -> Path:
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"[missing] {p}\n{hint}")
    return p


def print_config() -> None:
    print("REPO_ROOT   :", REPO_ROOT)
    print("OUTPUTS     :", OUTPUTS)
    print("COMFYUI_URL :", COMFYUI_URL)
    print("COMFYUI_DIR :", COMFYUI_DIR)
    print("FFMPEG      :", FFMPEG)
    print("SIMKAI      :", SIMKAI)
    print("MSYH/MSYHB  :", MSYH, "/", MSYHB)
    print("SONG_FLAC   :", SONG_FLAC)
    print("ASR_JSON    :", ASR_JSON)