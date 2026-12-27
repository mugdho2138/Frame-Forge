#!/bin/bash
# Run a script of one video with the shared engine:  ./run.sh 1 movie.py main 800 801 1 270 480 270 480 1 /tmp/look
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; N="$1"; shift
[ -f "$HERE/engine/libtrace.so" ] || bash "$HERE/engine/build.sh"
cd "$HERE/videos/video-$N/code"; PYTHONPATH="$HERE/engine" exec python3 "$@"
