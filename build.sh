#!/usr/bin/env bash
set -euo pipefail
started_at=$EPOCHREALTIME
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
export SLOPNEWS_TIMING_LOG="$(realpath -m "${SLOPNEWS_TIMING_LOG:-$out/Timing.jsonl}")"
export SLOPNEWS_TIMING_RUN="$(basename "$out"):$mode"
echo "Timing log: $SLOPNEWS_TIMING_LOG"
timed() { local phase=$1; shift; python "$root/engine/timing.py" run "$phase" -- "$@"; }
finish_timing() {
    local status=$?
    python "$root/engine/timing.py" record "build.$mode.total" "$started_at" "$EPOCHREALTIME" \
        --exit-code "$status" --kind total
    exit "$status"
}
trap finish_timing EXIT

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
python "$root/engine/timing.py" record build.setup "$started_at" "$EPOCHREALTIME" --kind total
timed check.stage python test_stage.py
timed check.models python test_models.py
timed check.delivery python test_delivery.py
timed check.editorial python test_editorial.py
timed check.pronunciation python test_pronunciation.py
timed check.pointers python test_pointers.py
timed check.timing python test_timing.py
timed check.preflight python preflight.py "$db"
timed check.editorial-report python editorial.py
timed check.story-history python "$root/newsroom.py" check "$out"
[[ $mode != check ]] || exit 0
timed assets.verify-or-fetch bash "$root/assets/get.sh"
mkdir bulletin
for asset in font.ttf voices.bin kokoro.onnx; do ln -s "$root/assets/$asset" .; done
timed preview.props python props.py
timed preview.cards python show.py
timed preview.storyboard python storyboard.py
timed preview.story-reservation python "$root/newsroom.py" preview "$out"
[[ $mode == render ]] || exit 0
timed review.pointer-gate python - <<'PYCODE'
from pathlib import Path
from models import archived
from pointers import require_review
if not archived():
    require_review(Path("."))
PYCODE
timed audio.narration python anchor.py >bulletin/times
timed audio.mix-and-captions python mixshow.py
timed video.props python props.py render
timed video.compose-and-encode python show.py render
timed finish.total bash finish-slop.sh
timed verify.master python "$root/verify.py" SlopNews-Master.mp4 200 --exact --stage
timed verify.delivery python "$root/verify.py" SlopNews.mp4 200 --exact --stage --delivery
timed history.geometry python models.py "$db"
timed history.stories python "$root/newsroom.py" render "$out"
