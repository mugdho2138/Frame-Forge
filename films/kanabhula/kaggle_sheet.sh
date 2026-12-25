#!/usr/bin/env bash
# The whole render sheet of Kanabhula on Kaggle's graphics card. Restart it freely: finished pictures are not drawn again.
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd); out=${FILM_OUT:-/kaggle/working}; cd "$root"
lib=$(ls /usr/local/nvidia/lib64/libEGL_nvidia.so.0 /usr/lib64-nvidia/libEGL_nvidia.so.0 /usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0 2>/dev/null | head -1)
[ -n "$lib" ] && { echo "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"$lib\"}}" > /tmp/nvidia.json; export __EGL_VENDOR_LIBRARY_FILENAMES=/tmp/nvidia.json LD_LIBRARY_PATH="$(dirname "$lib"):${LD_LIBRARY_PATH:-}"; }
{ apt-get -qq update; apt-get -qq install -y libegl1 libgl1 libgles2 ffmpeg libraqm0; } >/dev/null 2>&1
pip -q install -r requirements.txt cairocffi moderngl scipy opencv-python-headless uharfbuzz 2>&1 | grep -iv "incompatible\|resolver"
export PYTHONPATH="$root"; python -c "from stickman.render import context; print('drawn by:',context().info['GL_RENDERER'])"
cd films/kanabhula/code; mkdir -p /kaggle/temp/done; S=$(date +%s)
one() { k=/kaggle/temp/done/$(echo "$*" | tr ' /' '__'); [ -f "$k" ] || { python "$@" 2>&1 | grep -v WARN && touch "$k"; }; }
one fix.py ear_wide fog_empty ear_close; one fix.py father_calls father_asks he_shouts father_silent; one fix.py son_hears; one fix.py meal bag_seen tells; one fix.py caller_view run_hope run_fear run_fear2
python fix_sheet.py && cp ../images/kanabhula-fixed-shots.pdf "$out/" && echo "SHEET 1 READY $(( $(date +%s)-S )) s"
for g in "22" "23 24 25" "26" "27 28 29 30 31" "32 33 34" "36 37" "38 39 40" "41 42 43 44" "45" "47 48" "49 50 51" "52 53 54" "55 56" "57 58" "59 60" "61" "62 63 64" "65 66" "67 68 69" "70 71" "72 73" "74 75" "76"; do one rest.py $g; done
python rest_sheet.py; cp ../images/kanabhula-render-sheet.pdf "$out/"; cd ../images && zip -qr "$out/pictures.zip" fix rest && echo "ALL READY $(( $(date +%s)-S )) s"
