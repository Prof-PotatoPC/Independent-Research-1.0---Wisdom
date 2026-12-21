set -eu
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 MPLBACKEND=Agg
python -B regression.py
python -B run.py main &
a=$!
python -B run.py check &
b=$!
wait "$a"
wait "$b"
