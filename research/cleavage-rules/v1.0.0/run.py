"""Rebuild the Task 3 tables and research figure from the versioned evidence."""

import argparse
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
DEFAULT_DATA = HERE.parents[1] / "evidence" / "v1.0.0"


def run(data, output):
    data, output = data.resolve(), output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(data / "validate.py")], check=True)
    for script in ["molecular.py", "flynn.py", "tissue.py", "transfer.py"]:
        subprocess.run(
            [sys.executable, str(HERE / script), "--data-dir", str(data), "--output-dir", str(output)],
            check=True,
        )
    subprocess.run([sys.executable, str(HERE / "figure.py"), "--output-dir", str(output)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-dir", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(args.data_dir, args.output_dir)
