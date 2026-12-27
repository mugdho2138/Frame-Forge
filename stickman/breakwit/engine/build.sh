#!/bin/bash
# Builds libtrace.so. EMBREE = folder of an unpacked Embree 4.4 for Linux (include/ and lib/).
set -e
cd "$(dirname "$0")"; E="$(realpath "${EMBREE:?set EMBREE to the folder of Embree 4.4 for Linux}")"
gcc -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -I"$E/include" trace.c -o libtrace.so -L"$E/lib" -lembree4 -lm -lpthread -Wl,-rpath,"$E/lib"
