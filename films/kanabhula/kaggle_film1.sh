#!/usr/bin/env bash
# The first film (scenes 1 to 4) on Kaggle: bash kaggle_film1.sh [W H FPS]. Both graphics cards, four at a time; restart freely.
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd); W=${1:-2560}; H=${2:-1440}; FPS=${3:-30}; D=/kaggle/temp/film1_$W; mkdir -p "$D"; cd "$root"
[ -d /kaggle/working/sfx ] && cp -r /kaggle/working/sfx "$D/"
lib=$(ls /usr/local/nvidia/lib64/libEGL_nvidia.so.0 /usr/lib64-nvidia/libEGL_nvidia.so.0 /usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0 2>/dev/null | head -1)
[ -n "$lib" ] && { echo "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"$lib\"}}" > /tmp/nvidia.json; export __EGL_VENDOR_LIBRARY_FILENAMES=/tmp/nvidia.json LD_LIBRARY_PATH="$(dirname "$lib"):${LD_LIBRARY_PATH:-}"; }
[ -f /tmp/ready ] || { { apt-get -qq update; apt-get -qq install -y libegl1 libgl1 libgles2 ffmpeg libraqm0; } >/dev/null 2>&1; pip -q install -r requirements.txt cairocffi moderngl scipy opencv-python-headless uharfbuzz 2>&1 | grep -iv "incompatible\|resolver"; touch /tmp/ready; }
export PYTHONPATH="$root" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; for g in 0 1; do FF_GPU=$g python -c "from stickman.render import context; print('card $g:',context().info['GL_RENDERER'])"; done; nproc
cd films/kanabhula/code; S=$(date +%s); python film1_sound.py "$D"
printf '%s\n' "table:0/5" "table:1/5" "table:2/5" "table:3/5" "table:4/5" "night:0/5" "night:1/5" "night:2/5" "night:3/5" "night:4/5" "quarrel:0/3" "quarrel:1/3" "quarrel:2/3" "stall:0/2" "stall:1/2" "walkoff:0/2" "walkoff:1/2" "son" "dark" "rain" "autumn" "father" "plates" | nl -v0 -w1 -s' ' | xargs -P 4 -L 1 bash -c 'g=$(( $0 % 2 )); FF_GPU=$g python film1.py shots '"$D $W $H $FPS"' "$@" 2>&1 | grep --line-buffered -v WARN'
echo "drawn in $(( $(date +%s)-S )) s"; python film1_sound.py "$D" | tail -1; python film1.py cut "$D" /kaggle/working/kanabhula-1.mp4 $W $H $FPS; ls -la /kaggle/working/*.mp4; echo "FILM READY $(( $(date +%s)-S )) s"
