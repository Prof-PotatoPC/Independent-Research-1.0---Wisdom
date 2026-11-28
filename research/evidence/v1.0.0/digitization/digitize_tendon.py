"""Read public Mansoor figures. Inputs are the publisher's files linked in the README."""

import csv
import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

PANELS = {
    "S3A": ("3", 97, 448, 42, 294, 0, 0),
    "S3B": ("3", 638, 989, 42, 294, 50, 50),
    "S3C": ("3", 97, 448, 452, 705, 100, 100),
    "S3D": ("3", 638, 989, 452, 705, 150, 150),
    "S4A": ("4", 101, 448, 45, 316, 0, 50),
    "S4B": ("4", 641, 988, 45, 316, 50, 100),
    "S4C": ("4", 101, 448, 457, 729, 100, 150),
}

# Manual pixel readings at each point and both CI caps on Fig. 7 at width 1300.
# Separately read the same estimates as replotted in Fig. 5F or 6E.
# Center, upper cap, lower cap are entered in display y from the upper left.
DEGRADATION_MARKS = [
    ("S3A", 164, (344, 298, 380), "5F", 829, (213, 190, 231)),
    ("S4A", 343, (301, 271, 328), "6E", 158, (1014, 991, 1032)),
    ("S3B", 523, (436, 398, 468), "5F", 969, (259, 240, 275)),
    ("S4B", 702, (272, 240, 298), "6E", 468, (992, 969, 1012)),
    ("S3C", 881, (526, 486, 559), "5F", 1109, (303, 283, 320)),
    ("S4C", 1061, (393, 299, 455), "6E", 778, (1080, 1012, 1125)),
    ("S3D", 1240, (458, 415, 493), "5F", 1249, (270, 248, 287)),
]
RATE_AXES = {"7": (875, 22), "5F": (476, 54), "6E": (1425, 814)}

# A second visual reading of one distinct marker per panel. These independent
# reads do not seed the automated passes below.
VISUAL_READS = {
    "S3A": (2, "vehicle", 147),
    "S3B": (3, "enzyme", 196),
    "S3C": (4, "vehicle", 572),
    "S3D": (3, "vehicle", 607),
    "S4A": (5, "vehicle", 161),
    "S4B": (6, "vehicle", 181),
    "S4C": (2, "enzyme", 615),
}

def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def color_runs(image, x, top, bottom, arm, threshold, half_width):
    pixels = image[top:bottom + 1, x-half_width:x+half_width+1].astype(int)
    red, green, blue = np.moveaxis(pixels, -1, 0)
    if arm == "vehicle":
        mask = (blue-red > threshold) & (blue-green > 15)
    else:
        mask = (red-green > threshold) & (red-blue > threshold)
    foreground = mask.sum(axis=1) >= half_width + 1
    changes = np.diff(np.r_[False, foreground, False].astype(int))
    found = []
    min_width, max_width = (4, 11) if arm == "vehicle" else (9, 15)
    for first, stop in zip(np.where(changes == 1)[0], np.where(changes == -1)[0]):
        if min_width <= stop-first <= max_width:
            found.append(float(top + (first+stop-1)/2))
    return found


def read_force_obs(supplement_path):
    with zipfile.ZipFile(supplement_path) as file:
        images = {
            number: np.asarray(Image.open(io.BytesIO(file.read(f"word/media/image{number}.tiff"))).convert("RGB"))
            for number in ["3", "4"]
        }
    observations = []
    for panel, (asset, left, right, top, bottom, _, _) in PANELS.items():
        for time in [0.5, 1, 2, 3, 4, 5, 6, 7, 8]:
            x = round(left + (right-left)*time/8)
            for arm in ["vehicle", "enzyme"]:
                first = color_runs(images[asset], x, top, bottom, arm, 40, 2)
                second = color_runs(images[asset], x, top, bottom, arm, 54, 1)
                for index, y_a in enumerate(first, start=1):
                    nearby = [y_b for y_b in second if abs(y_b-y_a) <= 2]
                    if len(nearby) != 1 or sum(abs(nearby[0]-other) <= 2 for other in first) != 1:
                        continue
                    y_b = nearby[0]
                    t_manual, arm_manual, y_manual = VISUAL_READS[panel]
                    manual = y_manual if time == t_manual and arm == arm_manual and abs(y_manual-y_a) <= 3 else ""
                    y = (y_a+y_b)/2
                    force = 50*(bottom-y)/(bottom-top)
                    max_difference = max(1, abs(y_b-y_a), abs(manual-y_a) if manual != "" else 0)
                    observations.append({
                        "observation_id": f"MANSOOR26-{panel}-{arm}-{time}-{index}",
                        "condition_id": f"MANSOOR26-{panel}-{arm}",
                        "series_id": f"MANSOOR26-{panel}-{arm}-unlinked",
                        "source_locator": f"Supplementary Fig. {panel[1:]}",
                        "time_h": time,
                        "force_n": round(force, 2),
                        "time_reading_bound_h": round(8/(right-left), 4),
                        "force_reading_bound_n": round(50*max_difference/(bottom-top), 2),
                        "x_px": x,
                        "y_px_pass1": y_a,
                        "y_px_pass2": y_b,
                        "y_px_visual": manual,
                    })
    return observations


def scale_rate(y, figure):
    one, hundred = RATE_AXES[figure]
    return 10**(2*(one-y)/(one-hundred))/100


def read_rate_obs():
    observations = []
    for panel, x, positions, second_figure, second_x, second_positions in DEGRADATION_MARKS:
        rate, upper, lower = [scale_rate(y, "7") for y in positions]
        replicate, replicate_upper, replicate_lower = [scale_rate(y, second_figure) for y in second_positions]
        y = positions[0]
        bound = max(abs(rate-replicate), abs(rate-scale_rate(y-1, "7")))
        observations.append({
            "observation_id": f"MANSOOR26-{panel}-degradation-rate",
            "condition_id": f"MANSOOR26-{panel}-enzyme",
            "series_id": f"MANSOOR26-{panel}-enzyme-fit",
            "source_locator": f"Fig. 7, {panel} loading condition",
            "estimate_per_h": round(rate, 4),
            "source_ci95_low_per_h": round(lower, 4),
            "source_ci95_high_per_h": round(upper, 4),
            "reading_bound_per_h": round(bound, 5),
            "x_fig7_px": x,
            "y_fig7_px": y,
            "y_fig7_upper_cap_px": positions[1],
            "y_fig7_lower_cap_px": positions[2],
            "repeat_panel": second_figure,
            "repeat_x_px": second_x,
            "repeat_y_px": second_positions[0],
            "repeat_upper_cap_px": second_positions[1],
            "repeat_lower_cap_px": second_positions[2],
            "repeat_estimate_per_h": round(replicate, 4),
            "repeat_ci95_low_per_h": round(replicate_lower, 4),
            "repeat_ci95_high_per_h": round(replicate_upper, 4),
        })
    return observations


if __name__ == "__main__":
    write_csv(Path("tendon-force-reading.csv"), read_force_obs(Path("manuscript-supp.docx")))
    write_csv(Path("tendon-rate-reading.csv"), read_rate_obs())
