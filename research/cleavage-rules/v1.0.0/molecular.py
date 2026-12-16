#!/usr/bin/env python3
"""Fit frozen public molecular bead-survival conditions and score held-out forces."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, minimize_scalar


@dataclass(frozen=True)
class Point:
    observation_id: str
    condition_id: str
    split: str
    time: float
    value: float
    reading: float
    time_reading: float
    source_bar: float
    censored: bool
    axis_upper: float | None
    reported_note: str
    repeat: float | None
    source_url: str
    source_locator: str
    local_slope: float = 0.0


@dataclass(frozen=True)
class Assay:
    name: str
    train: tuple[str, str]
    holdout: str
    control_for: dict[str, str]
    scored_early_s: float
    background_exact: str
    timing_half_step: float


@dataclass(frozen=True)
class Scenario:
    name: str
    background: str = 'nearest'
    weighting: str = 'scaled'
    curve_time: str = 'time'
    reading: str = 'primary'
    timing: float = 0.0
    force_shift: int = 0
    graphical_multiplier: float = 1.0


ASSAYS = (
    Assay('camp', ('camp4_zero', 'camp4_3p6'), 'camp4_9p4',
          {'camp4_zero': 'camp4_control', 'camp4_3p6': 'camp4_control', 'camp4_9p4': 'camp4_control'},
          100.0, 'camp4_control', 5.0),
    Assay('adhikari', ('adhi2b_0p25', 'adhi2b_5p2'), 'adhi2b_15',
          {'adhi2b_0p25': 'adhi_s1_0p25', 'adhi2b_5p2': 'adhi_s1_6p2', 'adhi2b_15': 'adhi_s1_16p8'},
          300.0, 'adhi_s1_0p25', 15.0),
)
SATURATION_SCALES = (.25, 1.0, 4.0)
LOG_K_BOUNDS = (np.log(1e-6), np.log(2))
LOG_RATE_CHANGE_BOUNDS = (-8.0, 8.0)
BIOLOGY_URL = {
    'camp': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4',
    'adhikari': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2',
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def number(value: str, default: float = 0.0) -> float:
    return float(value) if value else default


def build_inputs(data_dir: Path):
    conditions = {r['condition_id']: r for r in read_csv(data_dir / 'conditions.csv')}
    points = read_csv(data_dir / 'cleavage-observations.csv')
    readings = {
        r['observation_id']: r
        for r in read_csv(data_dir / 'digitization' / 'molecular-timecourses.csv')
    }
    conditions_used = {
        c for a in ASSAYS for c in (*a.train, a.holdout, *a.control_for.values())
    }
    traces = {key: [] for key in conditions_used}
    for row in points:
        condition_id = row['condition_id']
        if condition_id not in traces or row['analysis_role'] not in {'fit', 'holdout', 'background'}:
            continue
        reading = readings[row['observation_id']]
        assay = 'camp' if condition_id.startswith('camp') else 'adhikari'
        status = reading['value_status']
        if status == 'within_segment_rescan_only':
            raise ValueError('Connecting-stroke readings must have context role.')
        value = float(row['y_value'])
        time = float(row['x_value'])
        allowance = float(row['reading_uncertainty_y'])
        left = row['limit_type'] == 'graphical_left_censored'
        bars = [float(row[k]) for k in ['source_ci_low', 'source_ci_high'] if row[k]]
        source_bar = max((abs(bound - value) for bound in bars), default=0.0)
        repeat = reading['repeat_signal_fraction']
        traces[condition_id].append(Point(
            row['observation_id'], condition_id, row['analysis_role'], time, value,
            allowance, float(row['reading_uncertainty_x']), source_bar, left,
            min(1.0, max(0.0, value) + allowance) if left else None,
            reading['note'], float(repeat) if repeat else None,
            reading['source_url'] or BIOLOGY_URL[assay], row['source_locator'],
        ))
    for condition_id, trace in traces.items():
        trace.sort(key=lambda point: point.time)
        times = [p.time for p in trace]
        values = [np.clip(p.value, 0, 1) for p in trace]
        slopes = np.gradient(values, times)
        traces[condition_id] = [replace(p, local_slope=float(slope)) for p, slope in zip(trace, slopes)]
    for assay in ASSAYS:
        expected = {assay.train[0]: 'fit', assay.train[1]: 'fit', assay.holdout: 'holdout'}
        expected.update({c: 'background' for c in assay.control_for.values()})
        for condition_id, role in expected.items():
            if conditions[condition_id]['role'] != role or {p.split for p in traces[condition_id]} != {role}:
                raise ValueError(f'Frozen role mismatch: {condition_id}')
            if traces[condition_id][0].time != 0:
                raise ValueError(f'Normalized time zero missing: {condition_id}')
    return conditions, traces


def time_weights(time, weighting):
    if len(time) == 1:
        return np.ones(1)
    if weighting == 'equal':
        return np.ones(len(time)) / len(time)
    time = np.asarray(time)
    midpoint = (time[1:] + time[:-1]) / 2
    edges = np.r_[0.0, midpoint, time[-1]]
    widths = np.diff(edges)
    return widths / widths.sum()


def scale(point, scenario):
    graphic = scenario.graphical_multiplier * np.hypot(point.reading, point.time_reading * point.local_slope)
    return float(np.hypot(graphic, point.source_bar))


def data_value(point, scenario, condition_sign):
    if scenario.reading == 'alternate' and point.repeat is not None and not point.censored:
        return point.repeat
    if scenario.reading == 'drop_flagged' and point.reported_note:
        return point.value
    if scenario.reading == 'shift_opposite' and not point.censored:
        return float(np.clip(point.value + condition_sign * scale(point, scenario), 0, 1))
    return point.value


def scenarios(assay):
    common = [
        Scenario('primary'),
        Scenario('native_fraction_fit', weighting='native'),
        Scenario('equal_point_spacing', curve_time='equal'),
        Scenario('no_background', background='none'),
        Scenario('reference_background', background='reference'),
        Scenario('alternate_digitization', reading='alternate'),
        Scenario('omit_cross_read_flags', reading='drop_flagged'),
        Scenario('higher_reading_allowance', graphical_multiplier=2),
        Scenario('delayed_exposure_sensitivity', timing=assay.timing_half_step),
        Scenario('advanced_exposure_sensitivity', timing=-assay.timing_half_step),
        Scenario('reference_high_loaded_low', reading='shift_opposite'),
        Scenario('reference_low_loaded_high', reading='shift_opposite'),
    ]
    if assay.name == 'camp':
        common.extend([Scenario('lower_loaded_force_sd', force_shift=-1), Scenario('upper_loaded_force_sd', force_shift=1)])
    return common


def fit_background(points):
    eligible = [p for p in points if p.time > 0]
    t = np.array([p.time for p in eligible])
    y = np.array([p.value for p in eligible])
    uncertainty = np.array([scale(p, Scenario('primary')) for p in eligible])
    w = time_weights(t, 'time')
    fit = minimize_scalar(
        lambda rate: np.sum(w * np.square((y - np.exp(-rate*t)) / uncertainty)),
        bounds=(0.0, 0.01), method='bounded', options={'xatol': 1e-14},
    )
    if not fit.success:
        raise RuntimeError('Unable to fit the no-enzyme background.')
    return float(fit.x)


def rule_name(rule, saturation_multiplier):
    if rule != 'saturation':
        return rule
    return 'saturation_fc_' + str(saturation_multiplier).replace('.', 'p')


def rate(theta, rule, force, reference_force, train_span, saturation_force):
    force_delta = np.asarray(force) - reference_force
    if rule == 'constant':
        deviation = 0.0
    elif rule == 'bell':
        deviation = theta[1] * (force_delta / train_span)
    else:
        deviation = -theta[1] * -np.expm1(-np.maximum(force_delta, 0.0) / saturation_force)
    return np.exp(theta[0] + deviation)


def predict(theta, rule, observation_model, force, reference_force, train_span, saturation_force, time, background, timing):
    enzyme_time = np.maximum(np.asarray(time) - timing, 0.0)
    enzyme_time = np.where(np.asarray(time) == 0.0, 0.0, enzyme_time)
    k = rate(theta, rule, force, reference_force, train_span, saturation_force)
    single = np.exp(-k * enzyme_time)
    if observation_model == 'single':
        signal = single
    elif observation_model == 'mixture':
        mixing, log_multiplier = theta[-2:]
        fast = np.exp(-k * np.exp(log_multiplier) * enzyme_time)
        signal = (1-mixing) * single + mixing * fast
    else:
        # Two initial tethers share the applied load evenly. After the first
        # cleaves, the remaining tether takes the full load. Beads release
        # once the last tether cleaves.
        fraction_double = theta[-1]
        exit_double = 2 * rate(theta, rule, force/2, reference_force, train_span, saturation_force)
        difference = exit_double - k
        stay_double = np.exp(-exit_double * enzyme_time)
        if abs(difference) < 1e-10:
            turn_single = exit_double * enzyme_time * single
        else:
            turn_single = exit_double * (single - stay_double) / difference
        signal = (1-fraction_double) * single + fraction_double * (stay_double + turn_single)
    return signal * np.exp(-background * np.asarray(time))


def model_setup(rule, observation_model):
    bounds = [LOG_K_BOUNDS]
    if rule == 'bell':
        bounds.append(LOG_RATE_CHANGE_BOUNDS)
    if rule == 'saturation':
        bounds.append((0.0, 12.0))
    if observation_model == 'mixture':
        bounds.extend([(0.0, 1.0), (0.0, np.log(100.0))])
    elif observation_model == 'two_tether':
        bounds.append((0.0, 1.0))
    base = [
        [np.log(.008), -.7 if rule=='bell' else .7],
        [np.log(.035), -2.0 if rule=='bell' else 2.0],
        [np.log(.003), .3],
    ]
    starts = []
    for idx, candidate in enumerate(base):
        start = candidate[:1] if rule == 'constant' else candidate
        if observation_model == 'mixture':
            start = start + [(.2, .6, .85)[idx], np.log((3, 15, 6)[idx])]
        elif observation_model == 'two_tether':
            start = start + [(.15, .55, .85)[idx]]
        starts.append(start)
    return np.array(bounds).T, starts


def finite_bounds(points):
    return np.array([p.axis_upper if p.censored else np.inf for p in points])


def fit_model(assay, scenario, rule, observation_model, saturation_force, traces, forces, backgrounds):
    ref = forces[assay.train[0]]
    span = forces[assay.train[1]] - ref
    # Only frozen fitting conditions enter the objective, with equal total
    # weight per condition and temporal weights within each condition.
    training = []
    for idx, condition in enumerate(assay.train):
        points = [
            p for p in traces[condition] if p.time > 0
            and (scenario.reading != 'drop_flagged' or not p.reported_note)
        ]
        times = np.array([p.time for p in points])
        sign = (1 - 2*idx) * (-1 if scenario.name == 'reference_low_loaded_high' else 1)
        values = np.array([data_value(p, scenario, sign) for p in points])
        upper = finite_bounds(points)
        uncertainty = np.array([scale(p, scenario) for p in points])
        weights = np.sqrt(time_weights(times, scenario.curve_time) / len(assay.train))
        if scenario.weighting == 'scaled':
            weights = weights / uncertainty
        training.append((condition, times, values, upper, weights))

    def objective(theta):
        residuals = []
        for condition, times, values, upper, weights in training:
            fitted = predict(theta, rule, observation_model, forces[condition], ref, span,
                             saturation_force, times, backgrounds[condition], scenario.timing)
            residual = np.where(np.isfinite(upper), np.minimum(upper-fitted, 0.0), values-fitted)
            residuals.append(residual * weights)
        return np.concatenate(residuals)

    bounds, starts = model_setup(rule, observation_model)
    fits = [least_squares(objective, p, bounds=bounds, max_nfev=800,
                          xtol=1e-9, ftol=1e-9, gtol=1e-9) for p in starts]
    fit = min(fits, key=lambda x: x.cost)
    rank = int(np.linalg.matrix_rank(fit.jac, tol=max(fit.jac.shape)*np.finfo(float).eps*np.linalg.norm(fit.jac, 2)))
    at_bound = bool(np.any(np.isclose(fit.x, bounds[0], rtol=0.0, atol=1e-5)) or
                    np.any(np.isclose(fit.x, bounds[1], rtol=0.0, atol=1e-5)))
    return fit, rank, at_bound


def emit_parameter_rows(params, assay, scenario, model, observation_model, fit, rank, at_bound,
                        forces, backgrounds, rule, saturation_force):
    ref_force = forces[assay.train[0]]
    fit_force = forces[assay.train[1]]
    holdout_force = forces[assay.holdout]
    gap = fit_force - ref_force
    theta = fit.x
    k0 = float(rate(theta, rule, ref_force, ref_force, gap, saturation_force))
    k1 = float(rate(theta, rule, fit_force, ref_force, gap, saturation_force))
    k2 = float(rate(theta, rule, holdout_force, ref_force, gap, saturation_force))
    groups = [assay.train[0], assay.train[1], assay.holdout]
    for condition, k in zip(groups, (k0,k1,k2)):
        fast = ''
        weight = ''
        intrinsic = k
        if observation_model == 'mixture':
            weight = float(theta[-2])
            fast = k * np.exp(theta[-1])
            intrinsic = weight * fast + (1 - weight)*k
        elif observation_model == 'two_tether':
            weight = float(theta[-1])
            intrinsic = (1-weight)*k
        base = dict(assay=assay.name, scenario=scenario.name, model=model, observation_model=observation_model,
                    condition_id=condition, split='holdout' if condition == assay.holdout else 'fit',
                    force_pN=forces[condition], reference_force_pN=ref_force,
                    fitted_background_s_inv=backgrounds[condition], rate_s_inv=k,
                    rate_ratio_to_reference=k/k0,
                    fast_component_s_inv=fast, fast_or_initial_double_fraction=weight,
                    model_initial_excess_bead_loss_s_inv=intrinsic,
                    beta_pN_inv=float(theta[1]/gap) if rule == 'bell' else '',
                    saturation_scale_pN=saturation_force if rule == 'saturation' else '',
                    saturation_log_drop=float(theta[1]) if rule == 'saturation' else '',
                    fit_cost=float(2*fit.cost), fit_n_parameters=len(theta), fit_jacobian_rank=rank,
                    fit_touched_bound=at_bound, optimizer_success=bool(fit.success), input_class='D',
                    saturation_scale_input_class='A' if rule=='saturation' else '',
                    uncertainty_kind='scenario sensitivity from aggregate curves',
                    source_url=BIOLOGY_URL[assay.name])
        params.append(base)


def emit_predictions(assay, scenario, model, observation_model, fit, traces, rule, saturation_force, forces, backgrounds):
    ref = forces[assay.train[0]]
    span = forces[assay.train[1]] - ref
    out = []
    for condition in (*assay.train, assay.holdout):
        points = traces[condition]
        predictions = predict(fit.x, rule, observation_model, forces[condition], ref, span, saturation_force,
                              [p.time for p in points], backgrounds[condition], scenario.timing)
        for p, yhat in zip(points, predictions):
            observed = p.value
            raw_residual = float(observed-yhat) if not p.censored else ''
            residual = (float(min(p.axis_upper-yhat, 0.0)) if p.censored
                        else float(observed-yhat))
            out.append(dict(assay=assay.name, scenario=scenario.name, model=model,
                            observation_model=observation_model, condition_id=condition, split=p.split,
                            observation_id=p.observation_id, time_s=p.time, force_pN=forces[condition],
                            observed_fraction=observed, predicted_fraction=float(yhat), residual_fraction=raw_residual,
                            scoring_residual_fraction=residual, scale_fraction=scale(p, scenario),
                            source_bar_allowance_fraction=p.source_bar, reading_allowance_fraction=p.reading,
                            graphical_upper_bound_fraction='' if p.axis_upper is None else p.axis_upper,
                            eligible_for_score=p.time>0 and (scenario.reading!='drop_flagged' or not p.reported_note),
                            graphical_left_censored=p.censored, fit_uses_alternate_or_perturbed_read=scenario.reading in {'alternate','shift_opposite'},
                            input_class='D', source_locator=p.source_locator, source_url=p.source_url))
    return out


def score_predictions(predictions, assay, scenario):
    scores = []
    for split, condition_ids in [('fit', assay.train), ('holdout', (assay.holdout,))]:
        for window in ['full', 'early']:
            selected = [
                r for r in predictions if r['split']==split and r['eligible_for_score']
                and (window=='full' or r['time_s'] <= assay.scored_early_s)
            ]
            per_condition = {c: [r for r in selected if r['condition_id']==c] for c in condition_ids}
            for condition, rows in [*per_condition.items(), ('all', selected)]:
                if not rows:
                    continue
                residual = np.array([r['scoring_residual_fraction'] for r in rows])
                halfspan = np.array([r['scale_fraction'] for r in rows])
                if condition == 'all':
                    # Rows are emitted condition by condition.
                    weighting = np.concatenate([time_weights([r['time_s'] for r in v], scenario.curve_time)
                                                for v in per_condition.values() if v])
                    weighting /= weighting.sum()
                else:
                    weighting = time_weights([r['time_s'] for r in rows], scenario.curve_time)
                entry = rows[0]
                scores.append(dict(assay=assay.name, scenario=scenario.name, model=entry['model'],
                                   observation_model=entry['observation_model'], split=split, score_window=window,
                                   condition_id=condition, points_scored=len(rows),
                                   censored_points_scored=sum(r['graphical_left_censored'] for r in rows),
                                   rmse_fraction=float(np.sqrt(np.mean(np.square(residual)))),
                                   weighted_rmse_fraction=float(np.sqrt(np.sum(weighting*residual**2))),
                                   scaled_rmse=float(np.sqrt(np.sum(weighting*(residual/halfspan)**2))),
                                   mean_signed_residual_fraction=float(np.sum(weighting*residual)),
                                   primary_score_units='bead fraction; scale-normalized score is unitless',
                                   uncertainty_kind='graphical allowances and reported bar widths; no independent assay n'))
    return scores


def graph_ratio_rows(assay, traces, background):
    ref, load = assay.train
    if assay.name=='camp':
        endpoints = [30]
    else:
        endpoints = [30, 60]
    rows = []
    for t in endpoints:
        ref_pt = next(p for p in traces[ref] if p.time==t)
        load_pt = next(p for p in traces[load] if p.time==t)
        effects = []
        for p, condition in [(ref_pt, ref), (load_pt, load)]:
            # Normalize by predicted enzyme-free survival on the same model.
            survival_bg = np.exp(-background[condition]*t)
            y_lo = max(0.0, p.value-scale(p, Scenario('primary')))
            y_hi = min(1.0, p.value+scale(p, Scenario('primary')))
            effects.append((bound((1-p.value/survival_bg)/t), bound((1-y_hi/survival_bg)/t),
                            bound((1-y_lo/survival_bg)/t)))
        r0, l0, h0 = effects[0]
        r1, l1, h1 = effects[1]
        for margin in [1.10,1.25,1.50]:
            lo = l1/h0 if h0>0 else None
            hi = h1/l0 if l0>0 else None
            comparison = 'overlaps band or upper bound unavailable'
            if lo is not None and hi is not None:
                if hi < 1/margin:
                    comparison = 'below band for this finite window'
                elif lo > margin:
                    comparison = 'above band for this finite window'
                elif lo > 1/margin and hi < margin:
                    comparison = 'inside band for this finite window'
            rows.append(dict(assay=assay.name, reference_condition_id=ref, loaded_condition_id=load,
                             window_start_s=0,window_end_s=t,reference_fractional_loss_s_inv=r0,
                             loaded_fractional_loss_s_inv=r1,ratio=r1/r0 if r0>0 else '',
                             ratio_graphical_lower='' if lo is None else lo,
                             ratio_graphical_upper='' if hi is None else hi,
                             equivalence_fold_margin=margin,band_lower=1/margin,band_upper=margin,
                             finite_window_band_comparison=comparison,
                             primary_initial_rate_decision='unresolved',
                             reason=('No post-origin nominal-zero marker within the reported ~10 s loaded transition.'
                                     if assay.name=='camp' else
                                     'Sampling starts at 30 s and early low-force observations rebound. Initial model and source covariance unresolved.'),
                             uncertainty_kind='combined graphical allowance and visible source bar; conditional on fitted sham',
                             source_url=BIOLOGY_URL[assay.name]))
    return rows


def bound(fraction):
    return max(0.0, fraction)


def early_window_audit(assay, traces):
    reference, loaded = assay.train
    positive = [{p.time for p in traces[c] if p.time>0 and not p.censored} for c in assay.train]
    shared = sorted(positive[0].intersection(positive[1]))
    first_common = shared[0]
    sham_limit = 100.0 if assay.name=='camp' else 60.0
    relevant_shams = list(dict.fromkeys([assay.control_for[reference],assay.control_for[loaded]]))
    sham_points = [p for c in relevant_shams for p in traces[c] if 0 < p.time <= sham_limit]
    source_scales = [scale(p, Scenario('primary')) for c in assay.train for p in traces[c] if 0<p.time<=first_common]
    sham_ceil = max((abs(1-p.value)+scale(p, Scenario('primary')) for p in sham_points), default=float('nan'))
    report_q = max(sham_ceil, max(source_scales)) if sham_points else ''
    if assay.name=='camp':
        kinetic_limit = 10.0
        limit_note = 'Published approximate 3.6 pN slope change. No independent nominal-zero post-origin sampling before it.'
    else:
        kinetic_limit = ''
        limit_note = 'No verified pre-redistribution/linear interval. At 0.25 pN the 30 s reading is below 60 s.'
    return dict(assay=assay.name, reference_condition_id=reference, loaded_condition_id=loaded,
                first_post_origin_reference_s=min(positive[0]), first_post_origin_loaded_s=min(positive[1]),
                first_shared_time_s=first_common, kinetic_limit_s=kinetic_limit, sham_check_through_s=sham_limit,
                sham_conditions='|'.join(relevant_shams), observed_sham_excursion_plus_allowance_fraction=sham_ceil,
                provisional_graphical_q_fraction=report_q, comparable_initial_window='unresolved',
                q_status='assay-specific graphical diagnostic; exposure matching, mechanical feedback and source precision incomplete',
                limitation=limit_note, source_url=BIOLOGY_URL[assay.name])


def emit_trajectory(assay, scenario, model, observation_model, fit, traces, rule, saturation_force, forces, backgrounds):
    f_ref = forces[assay.train[0]]
    span = forces[assay.train[1]] - f_ref
    result = []
    for c in (*assay.train, assay.holdout):
        times = np.linspace(0, traces[c][-1].time, 121)
        values = predict(fit.x, rule, observation_model, forces[c], f_ref, span,
                         saturation_force, times, backgrounds[c], scenario.timing)
        result.extend(dict(assay=assay.name, scenario=scenario.name, model=model, observation_model=observation_model,
                           condition_id=c, split=traces[c][0].split, time_s=t, force_pN=forces[c],
                           predicted_fraction=float(value), source_url=BIOLOGY_URL[assay.name])
                      for t,value in zip(times,values))
    return result


def dynamic_model_range(parameter_rows):
    rows = []
    group_keys = sorted({(r['assay'],r['model'],r['observation_model'],r['condition_id']) for r in parameter_rows})
    for assay,model,observation_model,condition in group_keys:
        relevant = [r for r in parameter_rows if (r['assay'],r['model'],r['observation_model'],r['condition_id']) ==
                    (assay,model,observation_model,condition)]
        primary = next(r for r in relevant if r['scenario']=='primary')
        ratio = [p['rate_ratio_to_reference'] for p in relevant]
        absolute = [p['rate_s_inv'] for p in relevant]
        rows.append(dict(assay=assay, model=model, observation_model=observation_model, condition_id=condition,
                         split=primary['split'], primary_rate_s_inv=primary['rate_s_inv'],
                         min_sensitivity_rate_s_inv=min(absolute),max_sensitivity_rate_s_inv=max(absolute),
                         primary_rate_ratio=primary['rate_ratio_to_reference'],min_sensitivity_rate_ratio=min(ratio),
                         max_sensitivity_rate_ratio=max(ratio),scenarios=len(relevant),
                         interval_type='deterministic sensitivity envelope; includes force/time origin alternatives; no confidence level'))
    return rows


def roadmap_example():
    unloaded = .05
    loaded = .005
    force = 3.6
    validation_force = 9.4
    log_slope = np.log(loaded/unloaded)/force
    predicted_ratio = np.exp(log_slope*validation_force)
    published_ratio = loaded/unloaded
    return [dict(assay='camp', check='roadmap two-load late-phase extrapolation',
                 calibration_reference_force_pN=0.0,calibration_reference_rate_s_inv=unloaded,
                 calibration_loaded_force_pN=force,calibration_loaded_rate_s_inv=loaded,
                 beta_pN_inv=float(log_slope),holdout_force_pN=validation_force,
                 predicted_rate_s_inv=float(unloaded*predicted_ratio),reported_slow_rate_s_inv=loaded,
                 predicted_rate_ratio=float(predicted_ratio),reported_slow_to_unloaded_rate_ratio=published_ratio,
                 reported_to_predicted_ratio=float(published_ratio/predicted_ratio), input_class='M source-fitted rates',
                 reported_uncertainty='not reported',note='Late loaded phases and unloaded source fit used only for this roadmap diagnostic.',
                 source_url=BIOLOGY_URL['camp'])]


def run(data_dir: Path, output_dir: Path):
    conditions, traces = build_inputs(data_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    params, predictions, scores, backgrounds, observation_ratios = [], [], [], [], []
    trajectories, early_windows = [], []
    for assay in ASSAYS:
        groups = (*assay.train, assay.holdout)
        early_windows.append(early_window_audit(assay, traces))
        controls = {c: fit_background(traces[c]) for c in set(assay.control_for.values())}
        for control, result in sorted(controls.items()):
            backgrounds.append(dict(assay=assay.name, condition_id=control, split='background',
                                    background_rate_s_inv=result, model='single exponential on normalized sham',
                                    source_url=traces[control][0].source_url, points_scored=len(traces[control])-1,
                                    uncertainty_kind='source digitization; independent assay variability unavailable'))
        observation_ratios += graph_ratio_rows(assay, traces, {c: controls[assay.control_for[c]] for c in groups})
        reference_gap = float(conditions[assay.train[1]]['load_value']) - float(conditions[assay.train[0]]['load_value'])
        for scenario in scenarios(assay):
            forces = {c: float(conditions[c]['load_value']) + scenario.force_shift*number(conditions[c]['load_uncertainty'])
                      for c in groups}
            b = {c: controls[assay.control_for[c]] for c in groups}
            if scenario.background=='none':
                b = dict.fromkeys(groups, 0.0)
            elif scenario.background=='reference':
                b = dict.fromkeys(groups, controls[assay.background_exact])
            for rule, saturation_multiplier in [('constant', None), ('bell', None),
                                                *(('saturation', f) for f in SATURATION_SCALES)]:
                fit_force = reference_gap*saturation_multiplier if saturation_multiplier is not None else None
                model = rule_name(rule, saturation_multiplier)
                obs_models = ['single','mixture']
                if assay.name == 'camp':
                    obs_models.append('two_tether')
                for observation_model in obs_models:
                    fit, rank, at_bound = fit_model(assay, scenario, rule, observation_model, fit_force,
                                                   traces, forces, b)
                    emit_parameter_rows(params, assay, scenario, model, observation_model, fit, rank,
                                        at_bound, forces, b, rule, fit_force)
                    shot = emit_predictions(assay, scenario, model, observation_model, fit, traces, rule,
                                            fit_force, forces, b)
                    if scenario.name=='primary':
                        predictions.extend(shot)
                        trajectories.extend(emit_trajectory(assay, scenario, model, observation_model, fit, traces,
                                                            rule, fit_force, forces, b))
                    scores.extend(score_predictions(shot, assay, scenario))
    write_csv(output_dir / 'molecular-parameters.csv', params)
    write_csv(output_dir / 'molecular-predictions.csv', predictions)
    write_csv(output_dir / 'molecular-scores.csv', scores)
    write_csv(output_dir / 'molecular-background.csv', backgrounds)
    write_csv(output_dir / 'molecular-observation-ratios.csv', observation_ratios)
    write_csv(output_dir / 'molecular-sensitivity-ranges.csv', dynamic_model_range(params))
    write_csv(output_dir / 'molecular-roadmap-check.csv', roadmap_example())
    write_csv(output_dir / 'molecular-early-window.csv', early_windows)
    write_csv(output_dir / 'molecular-trajectories.csv', trajectories)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    arguments = parser.parse_args()
    run(arguments.data_dir, arguments.output_dir)
