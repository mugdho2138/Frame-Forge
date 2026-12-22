#!/bin/bash
# draft.sh FIRST LAST : fast moving test, two workers. Seconds of film.
export PYTHONPATH="$(cd ../../.. && pwd):$(pwd)"; export FRAMEFORGE_DRAFT=1 LP_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python draft.py 0 2 "$@" & python draft.py 1 2 "$@" & wait
