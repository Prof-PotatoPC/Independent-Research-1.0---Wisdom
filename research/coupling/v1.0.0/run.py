"""Rebuild the versioned Task 7 results from Tasks 2, 3, 5 and 6."""

import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLBACKEND"] = "Agg"
if not __debug__:
    raise RuntimeError("Run without -O so release checks remain active")

import kinetics
import windows
import holdout
import spatial
import verify
import figure

if __name__ == "__main__":
    kinetics.assay()
    windows.main()
    holdout.molecular()
    holdout.fibrils()
    spatial.main()
    verify.checks()
    figure.main()
