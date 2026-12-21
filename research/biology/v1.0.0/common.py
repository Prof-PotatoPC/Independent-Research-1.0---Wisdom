from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def folder(task):
    return ROOT / task / "v1.0.0"


def read(task, name):
    return pd.read_csv(folder(task) / "results" / name)


def save(name, rows):
    pd.DataFrame(rows).to_csv(OUT / (name + ".csv"), float_format="%.12g", index=False)
