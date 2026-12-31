# -*- coding: utf-8 -*-
"""Build the static workbench bundle into content/ai-music-studio/workbench/.

Source lives in music-studio/workbench/src; output is plain files copied as-is so
kb-core's studio adapter can publish them under https://studio.midicn.com/workbench/.
The workbench page shell itself is rendered by kb-core (layouts/data/studio-workbench.html);
this script intentionally does NOT copy index.html to avoid clobbering the site shell.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
OUT = HERE.parents[2] / "ai-music-studio" / "workbench"
FILES = ["app.js", "styles.css", "vendor/mp4-muxer.js", "vendor/mp4-muxer.LICENSE.txt"]
LEGACY = re.compile(r"(?<![A-Za-z0-9_])M[1-4](?![A-Za-z0-9])")


def main() -> int:
    errors = []
    for rel in FILES:
        if not (SRC / rel).is_file():
            errors.append(f"missing source: {rel}")
    if errors:
        for e in errors:
            print("[workbench][FAIL] " + e)
        return 1
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "vendor").mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": "midicn.studio.workbench-bundle/v1",
        "built_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "files": {},
    }
    total = 0
    for rel in FILES:
        src = SRC / rel
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        data = dst.read_bytes()
        total += len(data)
        if rel.endswith(".js") and LEGACY.search(data.decode("utf-8", "replace")):
            errors.append(f"legacy short model code in {rel}")
        manifest["files"][rel] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    manifest["total_bytes"] = total
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if total > 3 * 1024 * 1024:
        errors.append(f"workbench bundle exceeds 3 MB before gzip: {total} bytes")
    if errors:
        for e in errors:
            print("[workbench][FAIL] " + e)
        return 1
    print(f"[workbench] OK -> {OUT} | files={len(FILES)} bytes={total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())