"""Task 7. Conditional site hazards. Time in s, strains and integrity as fractions."""

from pathlib import Path
import json
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIT = ROOT / "cleavage-rules/v1.0.0/results"
FE = ROOT / "intact/v1.0.0"
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
MATERIAL = json.loads((FE / "results/material.json").read_text())
PROXY = pd.read_csv(FIT / "transfer-proxy-contrasts.csv").set_index("proxy_id")
ANCHORS = dict(
    protect="flynn_low_over_slack_background_subtracted",
    saturate="flynn_low_over_slack_background_subtracted",
    minimum="tendon_static_C_over_slack",
    accelerate="lung_600kPa_linear_loss",
)
LAWS = ("flat", *ANCHORS)
MAPS = ("affine", "recruited", "energy")
STRAINS = (0.0, 0.02, 0.04, 0.08)


def drive(e, mapping):
    """Equivalent tensile drive in units of a 4% reference, limited to 2."""
    x = np.clip(np.asarray(e), 0.0, 0.08)
    if mapping == "affine":
        return x / 0.04
    if mapping == "recruited":
        return np.minimum(2.0, np.maximum(x - 0.01, 0.0) / 0.03)
    if mapping == "energy":
        return np.minimum(2.0, (x / 0.04) ** 2)
    raise ValueError(mapping)


def ratio(x, law, alpha=0.5, corner="ratio"):
    if law == "flat":
        return np.ones_like(x)
    key = "proxy_" + corner + "_1"
    r = PROXY.loc[ANCHORS[law], key]
    if law == "minimum":
        log_r = np.interp(
            x, [0.0, 1.0, 1.5], np.log([1.0, r, PROXY.loc["tendon_static_D_over_slack", key]])
        )
    elif law == "saturate":
        log_r = np.log(r) * np.expm1(-4 * x) / np.expm1(-4.0)
    else:
        log_r = np.log(r) * x
    return np.exp(alpha * log_r)


def rates(e, law, mapping="affine", access="matched", k0=0.001, alpha=0.5, corner="ratio"):
    """Return cleavage hazard (s^-1) and relative active concentration (1)."""
    x = drive(e, mapping)
    if access == "vehicle":
        c = np.zeros_like(x)
    elif access == "matched":
        c = np.ones_like(x)
    elif access in ("low", "high"):
        c = 1.0 + (-0.5 if access == "low" else 0.5) * np.minimum(x, 1.0)
    elif access == "mimic":
        c = ratio(x, "protect", alpha)
    else:
        raise ValueError(access)
    k = k0 * ratio(x, law, alpha, corner) * c
    if k0 < 0 or not np.all(np.isfinite(k) & (k >= 0) & (c >= 0)):
        raise ValueError("Invalid site rate or exposure")
    return k, c


def survive(s, k, dt):
    if dt < 0 or np.any(np.asarray(k) < 0):
        raise ValueError("Invalid rate or time")
    new = s * np.exp(-k * dt)
    if not np.all((new >= 0) & (new <= s) & (s <= 1)):
        raise ValueError("Invalid integrity")
    return new


def rupture(broken, e, threshold=None):
    """Optional prescribed mechanical test. A broken site stays in the chemical pool."""
    return np.logical_or(broken, False if threshold is None else np.asarray(e) >= threshold)


def multiplier(s, broken, power):
    return s**power * np.logical_not(broken)


def assay():
    # A unit-area virtual slice, using the axial material law of the aligned Task 6 case.
    # At these strains the second fiber slope is inactive. Constant-rate 6 s preload.
    E, g, tau = (MATERIAL[k] for k in ("E1", "g", "tau_s"))
    histories, grid = [], []
    tests = [(law, a) for law in LAWS for a in ("matched", "vehicle")]
    tests += [("flat", a) for a in ("low", "high", "mimic")]
    for law, access in tests:
        for e in STRAINS:
            k, c = rates(e, law, access=access)
            s, b = 1.0, False
            for i in range(21):
                t = i / 2
                if i:
                    s = survive(s, k, 0.5)
                    b = rupture(b, e)
                # Vehicle is identically zero cleavage at every imposed strain.
                lag = e * tau / 6 * (-np.expm1(-6 / tau)) * np.exp(-t / tau)
                force = E * (0.7 * (e + g * lag) + 0.3 * e * multiplier(s, b, 1))
                histories.append(
                    dict(
                        kind="virtual_A" if law == "flat" and access != "mimic" else "virtual_E+A",
                        law=law,
                        access=access,
                        strain=e,
                        slack=e <= 0,
                        travel_mm=e,
                        exposure_s=t,
                        relative_concentration=c,
                        relative_dose_s=c * t,
                        k_initial_per_s=k,
                        integrity=s,
                        cleaved=1 - s,
                        ruptured=int(b),
                        reaction_N=force,
                        abs_analytic_error=abs(1 - s + np.expm1(-k * t)),
                    )
                )
            if access != "matched":
                continue
            for m in MAPS:
                for alpha in (0.1, 0.5, 1.0):
                    for base in (0.0005, 0.001, 0.002):
                        for corner in ("low", "ratio", "high"):
                            h, _ = rates(e, law, m, k0=base, alpha=alpha, corner=corner)
                            grid.append(
                                dict(
                                    kind="virtual_A" if law == "flat" else "virtual_E+A",
                                    law=law,
                                    mapping=m,
                                    alpha=alpha,
                                    k0_per_s=base,
                                    corner=corner,
                                    strain=e,
                                    k_initial_per_s=h,
                                    R_initial=h / base,
                                    cleaved_1s=-np.expm1(-h),
                                    cleaved_10s=-np.expm1(-10 * h),
                                )
                            )
    hist, sweep = map(pd.DataFrame, (histories, grid))
    assert hist.abs_analytic_error.max() < 1e-13
    np.testing.assert_allclose(
        hist.query("access=='mimic'").cleaved,
        hist.query("access=='matched' and law=='protect'").cleaved,
        atol=1e-14,
    )
    assert not hist.query("access=='vehicle'").cleaved.any()
    hist.to_csv(OUT / "fixed.csv", index=False)
    sweep.to_csv(OUT / "sensitivity.csv", index=False)
    primary = hist.query("access=='matched' and exposure_s==10").copy()
    primary["R_initial"] = primary.k_initial_per_s / 0.001
    primary["cleaved_1s"] = hist.query("access=='matched' and exposure_s==1").cleaved.to_numpy()
    primary["cleaved_5s"] = hist.query("access=='matched' and exposure_s==5").cleaved.to_numpy()
    primary.rename(columns={"cleaved": "cleaved_10s"}).to_csv(OUT / "endpoints.csv", index=False)


if __name__ == "__main__":
    assay()
