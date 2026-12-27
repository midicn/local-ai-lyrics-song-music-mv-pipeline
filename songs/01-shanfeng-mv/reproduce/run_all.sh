#!/usr/bin/env bash
# local-ai-lyrics-song-music-mv-pipeline · bash runner (Linux / macOS / WSL)
# Examples:
#   ./run_all.sh                     # run 00 -> 09 with python3
#   ./run_all.sh 04 05               # only keyframes + shots
#   ./run_all.sh 06 07 08 09         # reuse included assets/audio + records; run from step 06
#   PYTHON=/path/to/python ./run_all.sh all
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PYTHON:-python3}"

declare -A MAP=(
  [00]=00_preflight.py [01]=01_gen_song_yue2.py [02]=02_check_song_asr.py [03]=03_master_song.py
  [04]=04_gen_keyframes.py [05]=05_gen_shots.py [06]=06_build_base.py [07]=07_composite_final.py
  [08]=08_make_deliverables.py [09]=09_verify_final.py
)
if [ "$#" -eq 0 ] || [ "${1:-}" = "all" ]; then
  LIST=(00 01 02 03 04 05 06 07 08 09)
else
  LIST=("$@")
fi
for s in "${LIST[@]}"; do
  key=$(printf "%02d" "$s")
  if [ -z "${MAP[$key]:-}" ]; then echo "Unknown step: $s" >&2; exit 2; fi
  echo ""
  echo "===== STEP $key · ${MAP[$key]} ====="
  "$PY" "$HERE/${MAP[$key]}"
done
echo ""
echo "All requested steps finished."