#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export NUMBA_NUM_THREADS="${NUMBA_NUM_THREADS:-2}"
python -c 'import core; core.regression()'
python screen.py
python grid.py
python alternatives.py
python holdouts.py
python granularity.py
python spatial_check.py
python followup.py
python report.py
python verify.py
