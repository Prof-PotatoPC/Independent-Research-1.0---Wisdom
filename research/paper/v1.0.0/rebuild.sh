#!/usr/bin/env bash
# Regenerate the numerical stages in a disposable, fully populated study tree.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
export NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
stage() (
    cd "$1/v1.0.0"
    shift
    for script in "$@"; do
        printf '\n%s / %s\n' "$PWD" "$script"
        python -B "$script.py"
    done
)
stage evidence validate
stage cleavage-rules run verify
stage load-sharing verify
stage intact study swine checks report fields
stage coupling run
(cd coupling/v1.0.0 && python -B playback.py results/Task7-ParaView.zip)
stage coupling verify
stage motor geometry analysis verify audit report
sh sign-map/v1.0.0/run.sh
stage conditioning run analysis diagnostics challenge figure verify
stage independent-checks adapt experiments followup paths summarize observations independent figure verify
stage relaxation archive adapt limits
(cd relaxation/v1.0.0 && python -B run.py main && python -B run.py check)
stage relaxation analysis joint figure verify
stage motion clearance mechanics optimize
(cd motion/v1.0.0 && bash execute.sh)
stage motion analysis spatial examples figure verify
stage biology evidence compare local figure verify
stage playback capture export
(cd playback/v1.0.0 && npm run build && npm test)
