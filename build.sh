#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
episode=${1:-example}
mode=${2:-preview}
case "$mode" in
  check|preview|render) ;;
  *) echo "Usage: bash build.sh [episode directory] [check|preview|render]"; exit 2 ;;
esac
mkdir -p "$root/output"
out=$(mktemp -d "$root/output/run-XXXXXX")
echo "Working directory: $out"
cp "$root"/engine/{*.py,finish-slop.sh} "$out/"
cp -- "$episode"/{episode.json,checks.md,sources.md} "$out/"
if [[ -f "$episode/stories.json" ]]; then cp -- "$episode/stories.json" "$out/"; fi
if [[ -n ${SLOPNEWS_STATE:-} ]]; then export SLOPNEWS_STATE="$(realpath -m "$SLOPNEWS_STATE")"; fi
if [[ -f "$episode/models.json" ]]; then cp -- "$episode/models.json" "$out/"; fi
for file in pointers.json pointer-review.json; do
    if [[ -f "$episode/$file" ]]; then cp -- "$episode/$file" "$out/"; fi
done
db="$root/.slopnews-geometry.sqlite"
cd "$out"
unset PYTHONOPTIMIZE
export LP_NUM_THREADS=2 OMP_NUM_THREADS=2
python test_stage.py
python test_models.py
python test_delivery.py
python test_editorial.py
python test_pronunciation.py
python test_pointers.py
python preflight.py "$db"
python editorial.py
python "$root/newsroom.py" check "$out"
[[ $mode != check ]] || exit 0
bash "$root/assets/get.sh"
mkdir bulletin
for asset in font.ttf voices.bin kokoro.onnx; do ln -s "$root/assets/$asset" .; done
python props.py
python show.py
python storyboard.py
python "$root/newsroom.py" preview "$out"
[[ $mode == render ]] || exit 0
python - <<'PYCODE'
from pathlib import Path
from models import archived
from pointers import require_review
if not archived():
    require_review(Path("."))
PYCODE
python anchor.py >bulletin/times
python mixshow.py
python props.py render
python show.py render
bash finish-slop.sh
python "$root/verify.py" SlopNews-Master.mp4 200 --exact --stage
python "$root/verify.py" SlopNews.mp4 200 --exact --stage --delivery
python models.py "$db"
python "$root/newsroom.py" render "$out"
