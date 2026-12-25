#!/usr/bin/env bash
# Everything FrameForge needs, on Linux, a cloud workspace or a Mac. Safe to run again.
set -uo pipefail
cd "$(dirname "$0")"
as=""; [ "$(id -u)" != 0 ] && command -v sudo >/dev/null && as="sudo"
if command -v apt-get >/dev/null; then
  need=""; command -v ffmpeg >/dev/null || need="$need ffmpeg"; command -v gcc >/dev/null || need="$need gcc"
  for l in libEGL.so.1:libegl1 libGL.so.1:libgl1 libGLESv2.so.2:libgles2 libcairo.so.2:libcairo2 libraqm.so.0:libraqm0; do ldconfig -p | grep -q "${l%%:*}" || need="$need ${l##*:}"; done
  ls /usr/lib/*/dri/swrast_dri.so /usr/lib/*/libgallium*.so >/dev/null 2>&1 || need="$need libgl1-mesa-dri"
  [ -n "$need" ] && { echo "installing:$need"; $as apt-get -qq update; $as env DEBIAN_FRONTEND=noninteractive apt-get -qq install -y $need >/dev/null || echo "could not install:$need"; }
elif command -v brew >/dev/null; then for p in ffmpeg cairo; do brew list "$p" >/dev/null 2>&1 || brew install "$p"; done; fi
py=$(command -v python3.12 || command -v python3 || command -v python)
if "$py" -m pip install -q -r requirements.txt 2>/tmp/ff-pip; then "$py" studio.py doctor; exit $?; fi
# a system Python that must not be changed: a place of its own
[ -d .venv ] || "$py" -m venv .venv || { cat /tmp/ff-pip; exit 1; }
.venv/bin/python -m pip install -q -r requirements.txt || exit 1
echo "Packages are in .venv. In every new terminal first run: . .venv/bin/activate"; .venv/bin/python studio.py doctor
