#!/bin/sh
# Linux with g++ and ispc (Ubuntu: apt-get install ispc). Picks the vector width of this processor.
set -e; cd "$(dirname "$0")"
T=avx2-i32x8; grep -q avx512dq /proc/cpuinfo && T=avx512skx-i32x16
ispc --woff -O3 --opt=fast-math --target=$T --pic trace.ispc -o trace.o
g++ -O3 -march=native -ffast-math -shared -fPIC tasks.cpp trace.o -o trace.so -lpthread
rm trace.o; echo "built for $T"
