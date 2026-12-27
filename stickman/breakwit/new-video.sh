#!/bin/bash
# Makes the folder of the next video:  ./new-video.sh "Title"
set -e
cd "$(dirname "$0")/videos"; n=1; while [ -e "video-$n" ]; do n=$((n+1)); done
mkdir -p "video-$n"/{code/audio,images,video}
printf '# Video %s: %s\n\nStatus: script\n' "$n" "${1:-no title yet}" > "video-$n/README.md"
printf '# %s\n' "${1:-no title yet}" > "video-$n/script.md"
echo "videos/video-$n"
