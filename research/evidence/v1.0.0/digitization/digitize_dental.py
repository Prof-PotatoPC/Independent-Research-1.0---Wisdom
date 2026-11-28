"""Reproduce extraction-force image readings from staged publisher figures.

See dental_sources-and-audit.md for retrieval, licensing and inclusion rules.
Run from the directory containing this script, the figure assets and landmarks.
"""

from collections import Counter
from pathlib import Path
import csv

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, find_objects, label


VERSION = "1.0.0"
DOI_2022 = "10.3390/jfb13020076"
DOI_2023 = "10.1186/s13036-023-00366-4"
URL_2022 = "https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004"
URL_2023 = "https://link.springer.com/article/10.1186/s13036-023-00366-4#Fig3"
ROOT_NAMES = {"T1": "PM1 mesial", "T2": "PM1 distal", "T3": "PM2 mesial", "T4": "PM2 distal"}
CALIBRATION = []

# Values in N, tick y hints, x interval with the horizontal ticks, and marker x labels.
HIGH_RES = {
    "T1": ([150, 100, 50], [294, 520, 743], (381, 394), 440, 1232, 11, (135, 743)),
    "T2": ([200, 150, 100], [290, 518, 743], (1431, 1446), 1492, 2284, 11, (145, 743)),
    "T3": ([300, 200, 100], [955, 1190, 1423], (382, 397), 439, 1236, 12, (890, 1516)),
    "T4": ([400, 300, 200, 100], [935, 1130, 1324, 1517], (1442, 1460), 1503, 2302, 12, (890, 1517)),
}
PDF_RES = {
    "T1": ([150, 100, 50], [102, 176, 249], (146, 152), 166, 426, 11, (58, 249)),
    "T2": ([200, 150, 100], [101, 175, 249], (492, 498), 511, 771, 11, (58, 249)),
    "T3": ([300, 200, 100], [319, 396, 472], (145, 152), 166, 427, 12, (306, 503)),
    "T4": ([400, 300, 200, 100], [311, 376, 439, 503], (495, 501), 514, 777, 12, (306, 503)),
}
ASSETS = {
    "tohar-web": "tohar-res-fig4.jpg",
    "tohar-pdf": "tohar-pdf-003.jpg",
    "ansbacher-web": "ansbacher-fig3.png",
    "ansbacher-pdf": "ansbacher-pdf-000.jpg",
}


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.int16)


def calibrate(a, label_name, panel, values, hints, x_range, padding, source_unit="N"):
    x_left, x_right = x_range
    darkness = a.max(axis=2) < 100
    pixel_positions = []
    for value, hint in zip(values, hints, strict=True):
        top = hint - padding
        scores = darkness[top:hint + padding + 1, x_left:x_right].sum(axis=1)
        assert scores.max() > 0
        rows = np.flatnonzero(scores >= 0.88 * scores.max())
        pixel_positions.append(float(top + rows.mean()))
    slope, intercept = np.polyfit(pixel_positions, values, 1)
    residual = np.asarray(values) - (slope * np.asarray(pixel_positions) + intercept)
    for value, pixel, error in zip(values, pixel_positions, residual, strict=True):
        CALIBRATION.append({
            "asset_id": label_name, "panel": panel, "axis": "force",
            "tick_value": value/1000 if source_unit == "kN" else value,
            "tick_unit": source_unit, "tick_value_N": value, "tick_pixel": f"{pixel:.3f}",
            "response_N_per_pixel": f"{slope:.9f}", "intercept_N": f"{intercept:.6f}",
            "tick_resid_N": f"{error:.6f}",
        })
    return float(slope), float(intercept), float(np.max(np.abs(residual)))


def color_clusters(a, repeat):
    red, green, blue = a.transpose(2,0,1)
    if repeat:
        masks = {"PBS": (blue-red > 22) & (green-red > 11), "ColG": (red-green > 44) & (red-blue > 34)}
    else:
        masks = {"PBS": (blue-red > 24) & (green-red > 10) & (blue-red < 130), "ColG": (red-green > 48) & (red-blue > 40) & (green < 220)}
    for arm, mask in masks.items():
        components, _ = label(mask)
        for index, (ys, xs) in enumerate(find_objects(components), start=1):
            width, height = xs.stop-xs.start, ys.stop-ys.start
            limits = ((2, 15) if repeat else (4, 42))
            if not all(limits[0] <= item <= limits[1] for item in (width, height)):
                continue
            y, x = np.where(components[ys, xs] == index)
            if len(x) < (4 if repeat else 12):
                continue
            # Repeat uses independently rasterized input and midrange instead of centroid.
            cen = ((lambda p: (p.min()+p.max()) / 2) if repeat else np.mean)
            yield arm, float(xs.start+cen(x)), float(ys.start+cen(y))


def read_tohar(asset, config, repeat):
    a = rgb(ASSETS[asset])
    markers = list(color_clusters(a, repeat))
    readings = {}
    for root, (ticks, hints, strip, start_x, end_x, count, ylim) in config.items():
        slope, intercept, residual = calibrate(a, asset, root, ticks, hints, strip, 6 if repeat else 27)
        spacing = (end_x-start_x)/(count-1)
        for arm, x, y in markers:
            if not (start_x-spacing/2 < x < end_x+spacing/2 and ylim[0] < y < ylim[1]):
                continue
            jaw = int(round((x-start_x)/spacing))+1
            assert abs(x - (start_x + (jaw-1)*spacing)) < spacing/3
            key = root, jaw, arm
            assert key not in readings
            readings[key] = x, y, slope*y+intercept, slope, residual
        assert sum(k[0] == root for k in readings) == 2*count
    return readings


def read_ansbacher(asset, landmarks, repeat):
    a = rgb(ASSETS[asset])
    slope, intercept, residual = calibrate(
        a, asset, "B", [400, 300, 200, 100], [1377, 1605, 1835, 2063], (190,211), 16, "kN"
    )
    darkness = a.max(axis=2) < (150 if repeat else 95)
    thickness = distance_transform_edt(darkness)
    readings = {}
    for item in landmarks:
        root, pair = item["root"], item["panel_pair"]
        for arm, prefix in [("ColG", "parent"), ("ColG-variant", "variant")]:
            x = int(item[f"{prefix}_x_px"])
            y = int(item[f"{prefix}_y_px"])
            if repeat:
                # The publisher PDF JPEG has one extra image row and column.
                x += round(x / 1545)
                y += round(y / 2480)
            search = 4
            ys, xs = slice(y-search,y+search+1), slice(x-search,x+search+1)
            tile = thickness[ys,xs]
            assert tile.max() >= 3
            if repeat:
                # Tolerant dark-core median supplies a separate center reading.
                found_y, found_x = np.where(tile >= 0.8*tile.max())
                dx, dy = float(np.median(found_x)), float(np.median(found_y))
            else:
                found_y, found_x = np.where(tile == tile.max())
                dx, dy = float(np.mean(found_x)), float(np.mean(found_y))
            cx, cy = x-search+dx, y-search+dy
            readings[root, pair, arm] = cx, cy, cy*slope+intercept, slope, residual
    return readings


def write_rows(path, rows):
    assert rows
    with path.open("w", newline="", encoding="utf-8") as handle:
        out = csv.DictWriter(handle, fieldnames=rows[0].keys())
        out.writeheader()
        out.writerows(rows)


def collect_rows(readings1, readings2, study):
    assert readings1.keys() == readings2.keys()
    tohar = study == "Tohar_2022"
    rows = []
    for (root, pair, arm), (x1, y1, f1, s1, residual1) in sorted(readings1.items()):
        x2, y2, f2, s2, residual2 = readings2[root,pair,arm]
        resolution_floor = max(abs(s1), abs(s2), residual1, residual2)
        repeat_delta = abs(f1-f2)
        rows.append({
            "data_version": VERSION, "study_id": study, "doi": DOI_2022 if tohar else DOI_2023,
            "source_url": URL_2022 if tohar else URL_2023, "source_locator": f"Figure 4A, {root}" if tohar else f"Figure 3B, {root}",
            "system": "ex situ porcine split mandibular premolar root", "root_code": root, "root_position": ROOT_NAMES[root],
            "panel_jaw_label": pair if tohar else "", "jaw_id": "", "id_status": "published panel ordinal; cross-panel identity unverified" if tohar else "no jaw labels published; no cross-panel linkage",
            "pair_id": f"{study}_{root}_{pair}", "pair_status": "matched by published root panel and jaw label" if tohar else "visible connector; plot-local ID assigned",
            "observation": "maximum measured axial extraction force", "arm": arm, "source_force_unit": "N" if tohar else "kN", "unit": "N",
            "value_N": f"{(f1+f2)/2:.2f}", "input_class": "digitized", "replicate_level": "split root within jaw", "n_represented": 1,
            "reading1_asset": "tohar-web" if tohar else "ansbacher-web", "reading1_x_px": f"{x1:.2f}",
            "reading1_y_px": f"{y1:.2f}", "reading1_N": f"{f1:.3f}", "reading2_asset": "tohar-pdf" if tohar else "ansbacher-pdf",
            "reading2_x_px": f"{x2:.2f}", "reading2_y_px": f"{y2:.2f}", "reading2_N": f"{f2:.3f}",
            "abs_repeat_difference_N": f"{repeat_delta:.3f}", "reading_uncertainty_N": f"{max(repeat_delta,resolution_floor):.3f}",
            "uncertainty_status": "digitization bound proxy only; source measurement uncertainty unreported",
            "coverage_status": "all colored marks in this panel" if tohar else "readable subset; percentage or mean of subset is selection-sensitive",
            "analysis_role": "external dental endpoint context; excluded from rate-law fitting",
        })
    return rows



FIGURE_4B = {
    "tohar-web": ([460, 577, 693, 809, 925, 1043], (2678, 2696), 13, 7, 40,
        [(2834, 912, 796, 1028), (3036, 861, 778, 946), (3238, 804, 656, 949), (3442, 760, 562, 957)]),
    "tohar-pdf": ([156, 194, 233, 271, 309, 348], (899, 907), 6, 2, 13,
        [(952, 304, 266, 342), (1019, 287, 260, 315), (1086, 269, 220, 316), (1152, 254, 189, 319)]),
}


def read_figure_4b(asset):
    a = rgb(ASSETS[asset])
    hint, strip, axis_pad, y_pad, x_pad, landmarks = FIGURE_4B[asset]
    slope, intercept, residual = calibrate(a, asset, "Figure 4B", [100,80,60,40,20,0], hint, strip, axis_pad)
    dark = a.max(axis=2) < 170
    values = {}
    for root, (x, *y_values) in zip(ROOT_NAMES, landmarks, strict=True):
        for statistic, y in zip(["mean difference", "upper bar endpoint", "lower bar endpoint"], y_values, strict=True):
            start = y-y_pad
            widths = dark[start:y+y_pad+1,x-x_pad:x+x_pad+1].sum(axis=1)
            pixels = np.flatnonzero(widths >= 0.8*widths.max()) + start
            values[(root, statistic)] = float(np.mean(pixels)*slope+intercept), slope, residual
    return values


def source_summaries():
    summaries = []
    def add(study, loc, root, statistic, value, unit, coverage, uncertainty, provenance="measured", r1="", r2="", u=""):
        tohar = study == "Tohar_2022"
        summaries.append({
            "data_version": VERSION, "study_id": study, "doi": DOI_2022 if tohar else DOI_2023,
            "source_url": URL_2022 if tohar else URL_2023, "source_locator": loc,
            "root_code": root, "test_arm": "ColG" if tohar else "ColG-variant", "comparator": "PBS" if tohar else "ColG",
            "reported_statistic": statistic, "value": value, "unit": unit, "input_class": provenance,
            "coverage": coverage, "reading1_value": r1, "reading2_value": r2, "reading_uncertainty": u,
            "uncertainty_status": uncertainty, "analysis_role": "reported dental endpoint context",
        })

    for root, count in zip(ROOT_NAMES,[11,11,12,12],strict=True):
        add("Tohar_2022", "Methods §2.5", root, "evaluable pairs stated", count, "pairs", "specified root class", "Author-stated count. Raw identities and animal-level uncertainty unavailable.")
    add("Tohar_2022", "Abstract", "All", "average force reduction reported", 20, "%", "averaging and denominator unspecified", "No uncertainty interval published for this number.")
    add("Tohar_2022", "Results §3.2", "All", "observations in threshold summary", 44, "roots as worded", "unreconciled with 46 in Methods and Figure 4A", "The two summary subsets cannot be linked from the public record.")
    add("Tohar_2022", "Results §3.2", "All", "reported reduction >20%", 20, "roots as worded", "reported as 20 of 44", "Threshold count not confirmed by Figure 4A under PBS denominator.")
    add("Tohar_2022", "Results §3.2", "All", "reported difference <5%", 5, "roots as worded", "reported alongside 44", "Threshold count not confirmed by Figure 4A for absolute percent difference under PBS denominator.")

    b1 = read_figure_4b("tohar-web")
    b2 = read_figure_4b("tohar-pdf")
    for (root,stat), (r1,s1,e1) in b1.items():
        r2, s2, e2 = b2[root,stat]
        u = max(abs(r2-r1), abs(s1), abs(s2), e1, e2)
        add("Tohar_2022", "Figure 4B", root, stat, f"{(r1+r2)/2:.2f}", "N", "PBS minus ColG aggregate; panel denominator unreported", "Bar type unclear. Reading error is digitization only.", "digitized", f"{r1:.3f}", f"{r2:.3f}", f"{u:.3f}")

    for root, percent in zip([*ROOT_NAMES,"All"], [12,13,8,6,11], strict=True):
        add("Ansbacher_2023", "Results, Measurement of force required for root extraction", root, "force reduction reported", percent, "%", "percentage as published; underlying pair count and weighting not specified", "No uncertainty interval accompanies the reported percentage.")
    return summaries


def main():
    with Path("ansbacher_line_landmarks_v1.0.0.csv").open(newline="") as handle:
        landmarks = list(csv.DictReader(handle))
    tohar1 = read_tohar("tohar-web", HIGH_RES, repeat=False)
    tohar2 = read_tohar("tohar-pdf", PDF_RES, repeat=True)
    ansbacher1 = read_ansbacher("ansbacher-web", landmarks, repeat=False)
    ansbacher2 = read_ansbacher("ansbacher-pdf", landmarks, repeat=True)
    rows = collect_rows(tohar1,tohar2,"Tohar_2022") + collect_rows(ansbacher1,ansbacher2,"Ansbacher_2023")
    assert len({(r["pair_id"], r["arm"]) for r in rows}) == len(rows)
    assert set(Counter(r["pair_id"] for r in rows).values()) == {2}
    assert all(float(r["value_N"]) > 0 for r in rows)
    write_rows(Path(f"dental_peak_force_v{VERSION}.csv"), rows)
    write_rows(Path(f"dental_reported_summaries_v{VERSION}.csv"), source_summaries())
    write_rows(Path(f"dental_digitization_calibration_v{VERSION}.csv"), CALIBRATION)
    print(Counter((r["study_id"],r["root_code"]) for r in rows))


if __name__ == "__main__":
    main()
