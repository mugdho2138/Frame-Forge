#!/usr/bin/env bash
# Renders a stickman film on Kaggle's graphics card at full quality. See KAGGLE.md.
#   bash stickman/kaggle.sh film.py [sound.mp3] [more options for "stickman film"]
set -euo pipefail
film=${1:?name the film file}; sound=${2:-}
shift; [ $# -gt 0 ] && shift
root=$(cd "$(dirname "$0")/.." && pwd); out=${FILM_OUT:-/kaggle/working}; work=/kaggle/temp/film; from=${FILM_IN:-/kaggle/input}
stop() { echo "STOPPED: $*"; exit 1; }

# The NVIDIA driver draws. Without it the processor would, slowly and unnoticed, so that is refused below.
lib=$(ls /usr/local/nvidia/lib64/libEGL_nvidia.so.0 /usr/lib64-nvidia/libEGL_nvidia.so.0 /usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0 2>/dev/null | head -1 || true)
if [ -n "$lib" ]; then
  echo "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"$lib\"}}" > /tmp/nvidia.json
  export __EGL_VENDOR_LIBRARY_FILENAMES=/tmp/nvidia.json LD_LIBRARY_PATH="$(dirname "$lib"):${LD_LIBRARY_PATH:-}"
fi
command -v ffmpeg >/dev/null && ldconfig -p | grep -q libEGL.so.1 || { apt-get -qq update; apt-get -qq install -y libegl1 libgl1 libgles2 ffmpeg; } >/dev/null 2>&1
cd "$root"
python -c "import moderngl, uharfbuzz, cairocffi, scipy" 2>/dev/null || pip -q install -r requirements.txt 2>&1 | grep -iv "incompatible\|resolver" || true
card=$(python -c "from stickman.render import context; print(context().info['GL_RENDERER'])")
echo "drawn by: $card"
case "$card" in *llvmpipe*|*softpipe*) [ -n "${ALLOW_SLOW:-}" ] || stop "no graphics card. Settings > Accelerator > GPU T4 x2, then run again";; esac

# The uploaded files are read-only, so the folder with the film is copied.
if [ -f "$film" ]; then path=$film; else path=$(find "$from" -name "$(basename "$film")" -type f 2>/dev/null | head -1); fi
[ -n "$path" ] || stop "$film was not found in $from"
mkdir -p "$work" "$out"; cp -r "$(dirname "$path")/." "$work/"
name=$(basename "$film" .py); args=()
if [ -n "$sound" ]; then [ -f "$work/$sound" ] || stop "$sound does not lie beside $film"; args=(--audio "$work/$sound"); fi
export PYTHONPATH="$root"; cd "$work"
python -m stickman film "$work/$name.py" --output "$out/$name.mp4" "${args[@]}" "$@" </dev/null 2>&1 | tail -25

# Is it whole and at full size?
info=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_packets -of csv=p=0 "$out/$name.mp4")
echo "$name.mp4: $info (width, height, frames a second, frames), $(du -h "$out/$name.mp4" | cut -f1)"
[ "${ANY_SIZE:-}" ] || [ "${info%%,*}" -ge 1080 ] || stop "the picture is smaller than 1080 wide"
ffmpeg -nostdin -y -loglevel error -i "$out/$name.mp4" -vf "fps=1/6,scale=270:-1,tile=6x3" -frames:v 1 "$out/$name-frames.jpg"
echo "RENDERED $out/$name.mp4"
