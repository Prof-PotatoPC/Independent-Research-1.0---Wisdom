"""Fit tissue proxy responses to held-out conditions in the Task 2 release."""

import argparse
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares


TENDON = 'Mansoor tendon'
LUNG = 'Deng lung'
TENDON_MODELS = ('constant', 'signed_monotone', 'heel_point_minimum')
LUNG_MODELS = ('exposure_only', 'stress_log_remaining', 'stress_linear_remaining')
TENDON_VARIANTS = ('source_CI_log', 'source_CI_native', 'equal_weight_log')
LUNG_VARIANTS = ('equal_weight', 'whisker_width_weight')


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def load_inputs(data_dir):
    conditions = {row['condition_id']: row for row in read_csv(data_dir / 'conditions.csv')}
    observations = read_csv(data_dir / 'cleavage-observations.csv')
    tendon, cyclic, lung, lung_context = [], [], [], []
    for observation in observations:
        condition = conditions[observation['condition_id']]
        source = condition['source_id']
        variable = observation['y_variable']
        if source == 'MANSOOR2026' and variable == 'force_model_degradation_rate':
            static = condition['loading_mode'].startswith('static')
            low = float(condition['load_low'])
            high = float(condition['load_high'])
            point = {
                'observation': observation, 'condition': condition,
                'x': (low + high) / 200, 'load_low': low, 'load_high': high,
                'value': float(observation['y_value']),
                'low': float(observation['source_ci_low']),
                'high': float(observation['source_ci_high']),
                'reading': float(observation['reading_uncertainty_y']),
            }
            (tendon if static else cyclic).append(point)
        if source == 'DENG2024' and variable in ('after-to-initial modulus ratio', 'fiber modulus'):
            point = {
                'observation': observation, 'condition': condition,
                'value': float(observation['y_value']),
                'load_low': float(condition['load_value']),
                'load_high': float(condition['load_value']),
            }
            if variable == 'after-to-initial modulus ratio':
                point.update(
                    low=float(observation['source_ci_low']),
                    high=float(observation['source_ci_high']),
                    reading=float(observation['reading_uncertainty_y']),
                )
            if condition['load_unit'] == 'kPa' and variable == 'after-to-initial modulus ratio':
                point['x'] = point['load_low'] / 300
                lung.append(point)
            else:
                lung_context.append(point)
    tendon.sort(key=lambda point: point['x'])
    lung.sort(key=lambda point: point['x'])
    if [point['x'] for point in tendon] != [0, 0.5, 1, 1.5]:
        raise ValueError('Expected the four frozen Mansoor static conditions')
    if [point['x'] for point in lung] != [0, 1, 2]:
        raise ValueError('Expected the three frozen Deng stress conditions')
    return tendon, cyclic, lung, lung_context


def design_matrix(model, points):
    x = np.array([point['x'] for point in points])
    intercept = np.ones(len(x))
    if model in ('constant', 'exposure_only'):
        return intercept[:, None]
    return np.column_stack((intercept, (x - 1) ** 2 if model == 'heel_point_minimum' else x))


def widths(variant, points):
    low = np.array([point['low'] for point in points])
    high = np.array([point['high'] for point in points])
    if variant == 'source_CI_log':
        return (np.log(high) - np.log(low)) / 3.92
    if variant == 'source_CI_native':
        return (high - low) / 3.92
    if variant == 'whisker_width_weight':
        return (high - low) / 2
    return np.ones(len(points))


def fit(assay, model, variant, points, values):
    matrix = design_matrix(model, points)
    scale = widths(variant, points)
    if assay == TENDON:
        if model == 'heel_point_minimum':
            bounds = ([-np.inf, 0], [np.inf, np.inf])
        else:
            bounds = (-np.inf, np.inf)
        initial = np.linalg.lstsq(matrix, np.log(values), rcond=None)[0]
        if model == 'heel_point_minimum':
            initial[1] = max(initial[1], 0)
        if variant == 'source_CI_native':
            result = least_squares(lambda beta: (np.exp(matrix @ beta) - values) / scale, initial, bounds=bounds)
        else:
            result = least_squares(lambda beta: (matrix @ beta - np.log(values)) / scale, initial, bounds=bounds)
        if not result.success:
            raise RuntimeError(f'Fit failed for {model}, {variant}: {result.message}')
        return result.x
    log_link = model == 'stress_log_remaining'
    target = np.log(values) if log_link else values
    if log_link and variant == 'whisker_width_weight':
        scale = scale / np.array([point['value'] for point in points])
    beta = np.linalg.lstsq(matrix / scale[:, None], target / scale, rcond=None)[0]
    if model == 'stress_linear_remaining' and np.any(matrix @ beta < 0):
        raise ValueError('Unexpected negative fitted training prediction for linear modulus model')
    return beta


def predict(assay, model, beta, points):
    fitted = design_matrix(model, points) @ beta
    if assay == TENDON or model == 'stress_log_remaining':
        return np.exp(fitted)
    return np.maximum(fitted, 0)


def perturbations(points, mode):
    if mode == 'digitization':
        intervals = [(point['value'] - point['reading'], point['value'] + point['reading']) for point in points]
    else:
        intervals = [(point['low'], point['high']) for point in points]
    return product(*intervals)


def signed_distance(prediction, low, high):
    if prediction < low:
        return prediction - low
    if prediction > high:
        return prediction - high
    return 0.0


def render_bound(interval, column):
    return float(interval[column]) if interval else ''


def observation_row(assay, point):
    observation = point['observation']
    condition = point['condition']
    return {
        'assay': assay, 'source_id': condition['source_id'],
        'source_locator': observation['source_locator'], 'condition_id': observation['condition_id'],
        'observation_id': observation['observation_id'], 'series_id': observation['series_id'],
        'loading_mode': condition['loading_mode'], 'loading_low': point['load_low'],
        'loading_high': point['load_high'], 'loading_unit': condition['load_unit'],
        'x_variable': observation['x_variable'], 'x_value': observation['x_value'], 'x_unit': observation['x_unit'],
        'observed': point['value'], 'outcome_unit': observation['y_unit'],
        'source_interval_type': observation['source_uncertainty_type'],
        'source_uncertainty_value': observation['source_uncertainty_value'],
        'source_interval_low': point.get('low', ''), 'source_interval_high': point.get('high', ''),
        'reading_uncertainty': point.get('reading', ''), 'input_provenance': observation['provenance'],
        'n_analyzed': observation['n_reported'], 'n_group': condition['n_reported'],
    }


def predict_row(assay, point, model, variant, split, prediction=None, digitization=None, source=None):
    low, high = point.get('low'), point.get('high')
    distance = signed_distance(prediction, low, high) if prediction is not None else ''
    return {
        **observation_row(assay, point), 'model': model, 'sensitivity': variant, 'split': split,
        'prediction': prediction if prediction is not None else '',
        'residual_observed_minus_prediction': (point['value'] - prediction) if prediction is not None else '',
        'prediction_minus_nearest_source_bound': distance,
        'prediction_within_source_bounds': (distance == 0) if prediction is not None else '',
        'prediction_digitization_low': render_bound(digitization, 0),
        'prediction_digitization_high': render_bound(digitization, 1),
        'prediction_source_corner_low': render_bound(source, 0),
        'prediction_source_corner_high': render_bound(source, 1),
    }


def score_rows(assay, model, variant, split, rows):
    residuals = np.array([row['residual_observed_minus_prediction'] for row in rows])
    half_width = np.array([(row['source_interval_high'] - row['source_interval_low']) / 2 for row in rows])
    outside = np.array([row['prediction_minus_nearest_source_bound'] for row in rows])
    return {
        'assay': assay, 'model': model, 'sensitivity': variant, 'split': split,
        'n_conditions': len(rows), 'rmse': float(np.sqrt(np.mean(residuals ** 2))),
        'mae': float(np.mean(abs(residuals))), 'outcome_unit': rows[0]['outcome_unit'],
        'rms_residual_div_source_half_width': float(np.sqrt(np.mean((residuals / half_width) ** 2))),
        'rmse_outside_source_bounds': float(np.sqrt(np.mean(outside ** 2))),
        'n_inside_source_bounds': int(np.sum(outside == 0)),
    }


def parameter_rows(assay, model, variant, beta, digit_sets, source_sets):
    if assay == TENDON:
        base = ('baseline_rate_at_heel' if model == 'heel_point_minimum' else 'baseline_rate_at_zero', '1/h', np.exp)
        slope = ('positive_heel_curvature' if model == 'heel_point_minimum' else 'signed_log_rate_slope',
                 'per normalized HP strain squared' if model == 'heel_point_minimum' else 'per normalized HP strain', float)
    else:
        base = ('remaining_modulus_at_zero_stress', '1', np.exp if model == 'stress_log_remaining' else float)
        slope = ('stress_coefficient', 'per 300 kPa', float)
    for i, (name, unit, convert) in enumerate((base, slope)[:len(beta)]):
        digits = [float(convert(value[i])) for value in [beta, *digit_sets]]
        source = [float(convert(value[i])) for value in [beta, *source_sets]] if source_sets else []
        yield {
            'assay': assay, 'model': model, 'sensitivity': variant, 'parameter': name,
            'estimate': float(convert(beta[i])), 'unit': unit, 'n_input_conditions': 4 if assay == TENDON else 3,
            'digitization_low': min(digits), 'digitization_high': max(digits),
            'source_corner_low': min(source) if source else '', 'source_corner_high': max(source) if source else '',
            'input_provenance': 'D', 'interval_type': 'deterministic corner sensitivity, endpoint envelope',
        }
    if assay == TENDON and model == 'heel_point_minimum':
        yield {
            'assay': assay, 'model': model, 'sensitivity': variant, 'parameter': 'fixed_minimum_location',
            'estimate': 100, 'unit': '% heel-point strain', 'n_input_conditions': 4,
            'digitization_low': '', 'digitization_high': '', 'source_corner_low': '', 'source_corner_high': '',
            'input_provenance': 'A', 'interval_type': 'fixed at source-defined heel-point landmark',
        }


def envelopes(assay, model, variant, train, tested, central):
    results = []
    for mode in ('digitization', 'source'):
        if mode == 'source' and assay == LUNG:
            results.append(([], [None] * len(tested)))
            continue
        fits = [fit(assay, model, variant, train, np.array(values)) for values in perturbations(train, mode)]
        predictions = np.array([predict(assay, model, beta, tested) for beta in fits] + [central])
        results.append((fits, list(zip(predictions.min(axis=0), predictions.max(axis=0)))))
    return results


def compare(assay, points, variants, models):
    parameters, predictions, scores = [], [], []
    for variant in variants:
        for model in models:
            fit_rows = []
            held_out_rows = []
            for holdout in [None, *range(len(points))]:
                train = [point for index, point in enumerate(points) if index != holdout]
                test = points if holdout is None else [points[holdout]]
                beta = fit(assay, model, variant, train, np.array([point['value'] for point in train]))
                estimates = predict(assay, model, beta, test)
                (digit_sets, digits), (source_sets, source) = envelopes(assay, model, variant, train, test, estimates)
                split = 'all_conditions_fit' if holdout is None else 'held_out_condition'
                rows = [predict_row(assay, point, model, variant, split, pred, digit, interval)
                        for point, pred, digit, interval in zip(test, estimates, digits, source)]
                if holdout is None:
                    parameters.extend(parameter_rows(assay, model, variant, beta, digit_sets, source_sets))
                    fit_rows.extend(rows)
                else:
                    held_out_rows.extend(rows)
            predictions.extend(fit_rows + held_out_rows)
            scores.append(score_rows(assay, model, variant, 'all_conditions_fit', fit_rows))
            scores.append(score_rows(assay, model, variant, 'leave_one_condition_out', held_out_rows))
    return parameters, predictions, scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args()
    tendon, cyclic, lung, lung_context = load_inputs(args.data_dir)
    tendon_result = compare(TENDON, tendon, TENDON_VARIANTS, TENDON_MODELS)
    lung_result = compare(LUNG, lung, LUNG_VARIANTS, LUNG_MODELS)
    parameters, predictions, scores = [left + right for left, right in zip(tendon_result, lung_result)]
    predictions.extend(predict_row(TENDON, point, '', '', 'cyclic_context') for point in cyclic)
    predictions.extend(predict_row(LUNG, point, '', '', 'intermittent_context') for point in lung_context)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / 'tissue-parameters.csv', parameters)
    write_csv(args.output_dir / 'tissue-predictions.csv', predictions)
    write_csv(args.output_dir / 'tissue-scores.csv', scores)


if __name__ == '__main__':
    main()
