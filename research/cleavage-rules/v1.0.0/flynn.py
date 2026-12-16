"""Reproduce Task 3's Flynn scleral fibril erosion fits from Task 2 CSVs."""

import argparse
import csv
import re
from pathlib import Path

import numpy as np


SOURCE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/'
CONDITIONS = ('zero', 'low', 'control')
PROFILES = (0.0, 0.1, 0.5, 0.9)
QUANTILES = (0.025, 0.5, 0.975)


def read_table(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def write_table(path, rows):
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, columns, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def load_evidence(data_dir):
    conditions = {
        row['condition_id'].removeprefix('FLYNN2013-'): row
        for row in read_table(data_dir / 'conditions.csv')
        if row['source_id'] == 'FLYNN2013'
    }
    flynn_condition_ids = {row['condition_id'] for row in conditions.values()}
    rows = [
        row for row in read_table(data_dir / 'cleavage-observations.csv')
        if row['condition_id'] in flynn_condition_ids
    ]
    rates = {
        row['condition_id'].removeprefix('FLYNN2013-'): row
        for row in rows if row['y_variable'] == 'early radial change rate dr/dt'
    }
    expected = {'zero': 'fit', 'low': 'fit', 'control': 'background', 'high': 'holdout'}
    for key, role in expected.items():
        row = rates[key]
        if (row['analysis_role'], row['y_unit'], row['source_uncertainty_type']) != (
            role, 'nm/s', 'source-reported SD'
        ):
            raise ValueError(f'Unexpected role, unit or uncertainty for {row["observation_id"]}')
    diameter = {
        key: [row for row in rows
              if row['condition_id'] == conditions[key]['condition_id']
              and row['analysis_role'] == expected[key]
              and row['y_variable'] == 'fibril diameter']
        for key in CONDITIONS
    }
    censor = next(row for row in rows if row['analysis_role'] == 'holdout'
                  and row['limit_type'] == 'right_censored')
    return conditions, rates, diameter, censor


def positive_part(value):
    return np.maximum(0, value)


def fit_rates(sham, slack, low, force, slack_weight, low_weight):
    """Fit effective rates through slack and low; all arrays share one draw axis."""
    k_slack = sham - slack
    k_low = sham - low
    flat = positive_part((slack_weight * k_slack + low_weight * k_low)
                         / (slack_weight + low_weight))
    valid = (k_slack > 0) & (k_low > 0)
    k_slack = k_slack[valid]
    k_low = k_low[valid]
    force = force[valid]
    flat = flat[valid]
    sham = sham[valid]
    signed_beta = np.log(k_low / k_slack) / force
    fits = {
        'constant': (flat, np.zeros_like(flat), np.zeros_like(flat)),
        'signed_exponential': (k_slack, np.zeros_like(flat), signed_beta),
    }
    protective = k_slack > k_low
    for floor_fraction in PROFILES:
        floor = np.where(protective, floor_fraction * k_low, 0)
        amplitude = np.where(protective, k_slack - floor, flat)
        beta = np.where(protective, np.log((k_low - floor) / (k_slack - floor)) / force, 0)
        fits[f'saturation_floor_{floor_fraction:g}'] = (amplitude, floor, beta)
    return sham, fits, valid, protective


def erosion(fit, force):
    amplitude, floor, beta = fit
    return floor + amplitude * np.exp(beta * force)


def fit_scalar(sham, slack, low, force, slack_weight, low_weight):
    background, fits, valid, _ = fit_rates(
        *[np.array([value]) for value in (sham, slack, low, force)], slack_weight, low_weight
    )
    if not all(valid):
        raise ValueError('A central enzyme-associated loss estimate was nonpositive.')
    return float(background[0]), {name: tuple(float(x[0]) for x in fit) for name, fit in fits.items()}


def quantiles(value):
    return tuple(float(x) for x in np.quantile(value, QUANTILES))


def parameter_rows(scenario, fit_name, center_sham, center_fit, sham_draws, draws,
                   load, low_draws, input_description):
    q0 = erosion(center_fit, 0)
    ql = erosion(center_fit, load)
    q0_draw = erosion(draws, 0)
    ql_draw = erosion(draws, low_draws)
    positive = q0_draw > 0
    parameters = [
        ('radial_background_drift', 'nm/s', center_sham, sham_draws),
        ('effective_erosion_slack', 'nm/s', q0, q0_draw),
        ('effective_erosion_low', 'nm/s', ql, ql_draw),
        ('low_to_slack_effective_erosion_ratio', '1', ql / q0, ql_draw[positive] / q0_draw[positive]),
        ('rate_exponent', '(pN/monomer)^-1', center_fit[2], draws[2]),
        ('erosion_floor', 'nm/s', center_fit[1], draws[1]),
    ]
    for name, unit, value, variation in parameters:
        low, middle, high = quantiles(variation)
        yield dict(scenario=scenario, model=fit_name, parameter=name, unit=unit,
                   estimate=value, sensitivity_p025=low, sensitivity_median=middle,
                   sensitivity_p975=high, uncertainty_basis=input_description,
                   retained_draw_count=len(variation), provenance='A fit; source data provenance in predictions')


def diagnostics(scenario, fit_name, high_force, high_force_draws, high_row, high_perturbed,
                sham, sham_draws, center_fit, draw_fit, valid, protective, uncertainty_basis,
                high_background=None, score_scope='matched radial summary'):
    background = sham if high_background is None else high_background
    background_draws = sham_draws if high_background is None else high_background
    observed = float(high_row['y_value'])
    source_sd = float(high_row['source_uncertainty_value'])
    sample_n = int(high_row['n_reported'])
    pred = float(background - erosion(center_fit, high_force))
    draw_predictions = background_draws - erosion(draw_fit, high_force_draws[valid])
    interval = quantiles(draw_predictions)
    residual_interval = quantiles(high_perturbed[valid] - draw_predictions)
    residual = observed - pred
    return dict(scenario=scenario, model=fit_name, score_scope=score_scope,
                observation_id=high_row['observation_id'], source_url=SOURCE,
                observed=observed, predicted=pred, residual_obs_minus_pred=residual, unit='nm/s',
                absolute_error=abs(residual), residual_per_source_SD=residual/source_sd,
                residual_per_source_SE=residual/(source_sd/np.sqrt(sample_n)),
                predicted_p025=interval[0], predicted_median=interval[1], predicted_p975=interval[2],
                residual_p025=residual_interval[0], residual_median=residual_interval[1],
                residual_p975=residual_interval[2], zero_in_residual_sensitivity_interval=(
                    residual_interval[0] <= 0 <= residual_interval[2]),
                retained_draw_fraction=valid.mean(), protective_order_fraction=protective.mean(),
                uncertainty_basis=uncertainty_basis)


def summary_models(conditions, rates, censor, rng):
    measured_mean = {key: float(row['y_value']) for key, row in rates.items()}
    source_sd = {key: float(row['source_uncertainty_value']) for key, row in rates.items()}
    se = {key: source_sd[key] / np.sqrt(int(row['n_reported'])) for key, row in rates.items()}
    f_low = float(conditions['low']['load_value'])
    f_high = float(conditions['high']['load_value'])
    count = 24000
    params, predictions, scores, curves, censor_rows = [], [], [], [], []
    configurations = (
        ('radial_SE', 'Normal mean perturbation; source SD divided by sqrt(n), fixed loads', se, 'normal', False, None),
        ('radial_SD', 'Normal perturbation on source SD scale, fixed loads', source_sd, 'normal', False, None),
        ('radial_t2', 'Student t, 2 df on source SE scale, fixed loads', se, 't', False, None),
        ('radial_load_spread', 'Normal source SE plus uniform quoted force-spread ranges (A)', se, 'normal', True, None),
        ('radial_zero_high_drift', 'Normal source SE, high sham drift set to zero (A)', se, 'normal', False, 0.),
    )
    normal = {key: rng.normal(size=count) for key in rates}
    student = {key: rng.standard_t(df=2, size=count) for key in rates}
    uniform_low = rng.uniform(-1, 1, size=count)
    uniform_high = rng.uniform(-1, 1, size=count)
    for scenario, basis, error, distribution, vary_load, high_background in configurations:
        weights = {key: 1 / error[key]**2 for key in ('zero', 'low')}
        all_load_low = np.full(count, f_low)
        all_load_high = np.full(count, f_high)
        if vary_load:
            all_load_low += float(conditions['low']['load_uncertainty']) * uniform_low
            all_load_high += float(conditions['high']['load_uncertainty']) * uniform_high
        random_error = normal if distribution == 'normal' else student
        draws = {key: measured_mean[key] + error[key] * random_error[key] for key in rates}
        b, center_fits = fit_scalar(
            *[measured_mean[key] for key in ('control', 'zero', 'low')],
            f_low, weights['zero'], weights['low'],
        )
        b_draws, fits, valid, protective = fit_rates(
            *[draws[key] for key in ('control', 'zero', 'low')],
            all_load_low, weights['zero'], weights['low'],
        )
        for model, center in center_fits.items():
            score = diagnostics(
                scenario, model, f_high, all_load_high, rates['high'], draws['high'], b, b_draws,
                center, fits[model], valid, protective, basis, high_background,
            )
            scores.append(score)
            params.extend(parameter_rows(scenario, model, b, center, b_draws, fits[model],
                                         f_low, all_load_low[valid], basis))
            for key, force in [('zero', 0), ('low', f_low), ('control', 0), ('high', f_high)]:
                predicted = b if key == 'control' else b - erosion(center, force)
                lo, hi = '', ''
                if key == 'high':
                    predicted, lo, hi = score['predicted'], score['predicted_p025'], score['predicted_p975']
                predictions.append(dict(scenario=scenario, model=model, condition=key,
                                        observation_id=rates[key]['observation_id'], source_url=SOURCE,
                                        series_id=rates[key]['series_id'], analysis_role=rates[key]['analysis_role'],
                                        x_variable='initial_force_per_monomer', x_value=force, x_unit='pN/monomer',
                                        observed=measured_mean[key], predicted=predicted,
                                        residual_obs_minus_pred=measured_mean[key]-predicted, unit='nm/s',
                                        source_SD=source_sd[key], sample_n=int(rates[key]['n_reported']),
                                        predicted_p025=lo, predicted_p975=hi, data_provenance='M source-inferred',
                                        observation_model='signed radial drift minus nonnegative effective erosion'))
            if scenario == 'radial_SE':
                curve_rows(curves, model, b, center, fits[model], b_draws, f_high)
                threshold = float(2 * erosion(center, f_high) * float(censor['y_value']))
                censor_rows.append(dict(model=model, source_url=SOURCE,
                                        observation_id=censor['observation_id'], censor_time_s=censor['y_value'],
                                        fibrils_surviving=censor['n_reported'],
                                        minimum_D0_for_nonexhaustion_nm=threshold,
                                        assumptions='constant effective erosion at initial high load; optical sham drift omitted',
                                        score='unscorable as failure without initial diameter and rupture law'))
    return params, predictions, scores, curves, censor_rows


def curve_rows(output, model, background, center, draws, draw_background, high_force):
    sample_indices = np.linspace(0, len(draw_background)-1, 1600, dtype=int)
    fit_sample = tuple(parameter[sample_indices] for parameter in draws)
    forces = sorted(set(np.linspace(0, 26.4, 67)).union({1.8, high_force}))
    for force in forces:
        radial_prediction = background - erosion(center, force)
        uncertainty_values = draw_background[sample_indices] - erosion(fit_sample, force)
        low, median, high = quantiles(uncertainty_values)
        output.append(dict(scenario='radial_SE', model=model, x_value=force, x_unit='pN/monomer',
                           predicted=radial_prediction, p025=low, median=median, p975=high, unit='nm/s',
                           provenance='A fit from M source-inferred cohort summaries'))


def nominal_time(row):
    return int(re.search(r'Nominal probe time (\d+) s', row['notes'])[1])


def linear_fit(time, ordinate):
    time_center = time - time.mean(axis=-1, keepdims=True)
    slope = np.sum(time_center * ordinate, axis=-1) / np.sum(time_center**2, axis=-1)
    intercept = ordinate.mean(axis=-1) - slope * time.mean(axis=-1)
    return intercept, slope


def diameter_transform(time, diam, kind):
    if kind == 'linear_diameter':
        intercept, slope = linear_fit(time, diam)
        return intercept, slope, slope / 2
    intercept, slope = linear_fit(time, np.log(diam))
    return intercept, slope, np.exp(intercept) * slope / 2


def fit_diameter(conditions, rates, diameter, rng):
    params, predictions, scores, curves = [], [], [], []
    f_low = float(conditions['low']['load_value'])
    f_high = float(conditions['high']['load_value'])
    high_obs = float(rates['high']['y_value'])
    high_se = float(rates['high']['source_uncertainty_value']) / np.sqrt(int(rates['high']['n_reported']))
    count = 6000
    for end in (900, 1200):
        for kind in ('linear_diameter', 'log_diameter'):
            scenario = f'{kind}_300_{end}s'
            basis = 'Fig. 4 reading envelopes only; arbitrary uniform raster perturbations, no biological precision'
            slopes, variations = {}, {}
            for key in CONDITIONS:
                reps = [row for row in diameter[key] if 300 <= nominal_time(row) <= end]
                time = np.array([nominal_time(row) - 300 for row in reps], dtype=float)
                target = np.array([float(row['y_value']) for row in reps])
                dx = np.array([float(row['reading_uncertainty_x']) for row in reps])
                dy = np.array([float(row['reading_uncertainty_y']) for row in reps])
                intercept, slope, radial_at_start = diameter_transform(time, target, kind)
                slopes[key] = radial_at_start
                _, _, variations[key] = diameter_transform(
                    time + rng.uniform(-1, 1, size=(count, len(reps))) * dx,
                    target + rng.uniform(-1, 1, size=(count, len(reps))) * dy, kind,
                )
                time_curve = np.linspace(300, end, 51)
                curve_y = intercept + slope * (time_curve - 300)
                display_y = np.exp(curve_y) if kind == 'log_diameter' else curve_y
                curves.extend(dict(scenario=scenario, model=kind, condition=key, x_value=x, x_unit='s',
                                   predicted=y, unit='nm', provenance='A fit from D source-inferred Fig. 4')
                              for x, y in zip(time_curve, display_y, strict=True))
                predicted_fit_y = intercept + slope * time
                if kind == 'log_diameter':
                    predicted_fit_y = np.exp(predicted_fit_y)
                for row, measured, fitted in zip(reps, target, predicted_fit_y, strict=True):
                    predictions.append(dict(scenario=scenario, model=kind, condition=key,
                                            observation_id=row['observation_id'], source_url=SOURCE+'#F4',
                                            series_id=row['series_id'], analysis_role=row['analysis_role'],
                                            x_variable='nominal_time', x_value=nominal_time(row), x_unit='s',
                                            observed=measured, predicted=fitted,
                                            residual_obs_minus_pred=measured-fitted, unit='nm',
                                            reading_bound_x=row['reading_uncertainty_x'],
                                            reading_bound_y=row['reading_uncertainty_y'], sample_n=1,
                                            data_provenance='D source-inferred', observation_model=kind,
                                            scope='descriptive common window; earliest point was 300 s'))
                lo, med, hi = quantiles(variations[key])
                params.append(dict(scenario=scenario, model=kind, parameter=f'{key}_signed_radial_at_window_start',
                                   unit='nm/s', estimate=radial_at_start, sensitivity_p025=lo,
                                   sensitivity_median=med, sensitivity_p975=hi, uncertainty_basis=basis,
                                   retained_draw_count=count, provenance='A fit from D source-inferred Fig. 4'))
            b, centers = fit_scalar(
                *[slopes[key] for key in ('control', 'zero', 'low')], f_low, 1, 1,
            )
            b_draws, fit_draws, valid, protective = fit_rates(
                *[variations[key] for key in ('control', 'zero', 'low')], np.full(count, f_low), 1, 1,
            )
            for model, center in centers.items():
                params.extend(parameter_rows(scenario, model, b, center, b_draws, fit_draws[model],
                                             f_low, np.full(valid.sum(), f_low), basis))
                scores.append(diagnostics(
                    scenario, model, f_high, np.full(count, f_high), rates['high'],
                    high_obs + high_se * rng.normal(size=count), b, b_draws,
                    center, fit_draws[model], valid, protective, basis + ' and high cohort SE',
                    score_scope='exploratory proxy mismatch: one late-window trace vs early cohort summary',
                ))
    return params, predictions, scores, curves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', required=True, type=Path, help='Task 2 evidence v1.0.0 directory')
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args()
    conditions, rates, diameter, censor = load_evidence(args.data_dir)
    args.output_dir.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(4103)
    params, predictions, scores, curves, censor_rows = summary_models(conditions, rates, censor, rng)
    d_params, d_predictions, d_scores, d_curves = fit_diameter(conditions, rates, diameter, rng)
    write_table(args.output_dir / 'flynn-parameters.csv', params + d_params)
    write_table(args.output_dir / 'flynn-predictions-residuals.csv', predictions + d_predictions)
    write_table(args.output_dir / 'flynn-heldout-scores.csv', scores + d_scores)
    write_table(args.output_dir / 'flynn-curves.csv', curves + d_curves)
    write_table(args.output_dir / 'flynn-censoring.csv', censor_rows)


if __name__ == '__main__':
    main()
