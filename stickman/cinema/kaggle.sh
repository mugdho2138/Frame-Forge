#!/usr/bin/env bash
# A whole film on Kaggle's two cards: bash stickman/cinema/kaggle.sh films/kanabhula/code film1 [WxH] [FPS] [more options of produce.py]
# Start it again after any stop: finished pieces stay. Stops by itself when no graphics card draws. RENDERED is printed only for a checked file.
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd); code=$1; film=$2; size=${3:-1920x1080}; fps=${4:-30}; shift $(( $# < 4 ? $# : 4 )); if [ -d /kaggle ]; then T=/kaggle/temp OUT=/kaggle/working; else T=${TMPDIR:-/tmp}/ff OUT=${OUT:-$PWD}; fi; name=$(basename "$code"); [ "$name" = code ] && name=$film; D=$T/$name-$size-$fps; mkdir -p "$D"; s=$(date +%s)
lib=$(ls /usr/local/nvidia/lib64/libEGL_nvidia.so.0 /usr/lib64-nvidia/libEGL_nvidia.so.0 /usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0 2>/dev/null | head -1)
[ -n "$lib" ] && { echo "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"$lib\"}}" > /tmp/nvidia.json; export __EGL_VENDOR_LIBRARY_FILENAMES=/tmp/nvidia.json LD_LIBRARY_PATH="$(dirname "$lib"):${LD_LIBRARY_PATH:-}"; }
[ -f /tmp/ready ] || { { apt-get -qq update; apt-get -qq install -y gcc libegl1 libgl1 libgles2 ffmpeg libraqm0; } >/dev/null 2>&1; pip -q install -r "$root/requirements.txt" cairocffi moderngl scipy opencv-python-headless uharfbuzz 2>&1 | grep -iv "incompatible\|resolver"; touch /tmp/ready; }
export PYTHONPATH="$root" PYTHONUNBUFFERED=1; n=$(nvidia-smi -L | wc -l); echo "ready after $(( $(date +%s)-s )) s, $n card(s), $(nproc) processors"
for g in $(seq 0 $((n-1))); do FF_GPU=$g python -c "from stickman.render import context; print('card $g:',context().info['GL_RENDERER'])"; done
[ -d "$OUT/sfx" ] && cp -r "$OUT/sfx" "$D/"; cd "$root/$code" 2>/dev/null || cd "$code"; [ -f plan.json ] && [ ! -f "${film}_sound.py" ] && python -c "from stickman.cinema.kit import sound; m,v=sound('.'); print('sounds without a file:', m or 'none')" && cp sound.wav "$D/"; [ -f "${film}_sound.py" ] && python "${film}_sound.py" "$D" | tail -1
python -m stickman.cinema.produce "$film" "$D" "$OUT/$name.mp4" --size "$size" --fps "$fps" $([ -f "$D/sound.wav" ] && echo --sound "$D/sound.wav") "$@"; r=$?; cp "$D/manifest.json" "$OUT/$name-manifest.json"; echo "from start to end $(( $(date +%s)-s )) s"; exit $r
