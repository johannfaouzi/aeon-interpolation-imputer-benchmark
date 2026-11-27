"""Benchmark InterpolationImputer against aeon's SimpleImputer.

For each dataset and resample, values are removed from the train and test sets
(the same masks for every imputer), the missing values are imputed with each
imputer, and two things are recorded:

- the imputation error on the removed values (normalized by the standard
  deviation of each series, so that it is comparable across datasets);
- the test accuracy of several fast classifiers trained on the imputed data.

The full data (no missing values) gives an upper bound for the accuracy. A few
UCR datasets with real missing values are also evaluated (accuracy only, since
the true values are unknown).

Results are written to one CSV file per (dataset, resample), so an interrupted
run can be resumed. Use ``analyze.py`` to summarize them.

Examples
--------
Quick check (a few minutes)::

    python benchmark.py --datasets GunPoint ItalyPowerDemand --resamples 2 \
        --rates 0.2 0.5 --classifiers 1nn-euclidean minirocket --no-real-missing

Full run (defaults: 27 datasets, 10 resamples, 3 scenarios, 5 rates)::

    python benchmark.py --n-jobs 8
"""

import argparse
import importlib.metadata
import json
import os
import platform
import sys
import time
import traceback
import warnings
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from aeon.benchmarking.resampling import stratified_resample_data
from aeon.classification.convolution_based import MiniRocketClassifier
from aeon.classification.distance_based import KNeighborsTimeSeriesClassifier
from aeon.classification.feature_based import Catch22Classifier
from aeon.classification.interval_based import TimeSeriesForestClassifier
from aeon.datasets import load_classification
from aeon.transformations.collection import InterpolationImputer, SimpleImputer
from joblib import Parallel, delayed
from sklearn.metrics import accuracy_score, balanced_accuracy_score

# Univariate, equal-length UCR datasets without missing values, from 15 to
# 2844 time points, with small to moderate numbers of series.
DEFAULT_DATASETS = [
    # short (<= 100 time points)
    "SmoothSubspace",
    "ItalyPowerDemand",
    "Chinatown",
    "SyntheticControl",
    "TwoLeadECG",
    "MoteStrain",
    "ECG200",
    # medium (100 to 500 time points)
    "CBF",
    "Plane",
    "GunPoint",
    "ArrowHead",
    "Trace",
    "ToeSegmentation1",
    "Coffee",
    "FaceFour",
    "OSULeaf",
    "Ham",
    "Beef",
    # long (> 500 time points)
    "Earthquakes",
    "Car",
    "Lightning2",
    "Computers",
    "ACSF1",
    "SemgHandGenderCh2",
    "CinCECGTorso",
    "HouseTwenty",
    "Rock",
]

# UCR datasets that contain real missing values.
REAL_MISSING_DATASETS = [
    "DodgerLoopDay",
    "DodgerLoopGame",
    "DodgerLoopWeekend",
    "MelbournePedestrian",
]

SCENARIOS = ("points", "gaps", "ends")
DEFAULT_RATES = (0.05, 0.1, 0.2, 0.4, 0.6)

IMPUTERS = {
    "simple-mean": lambda: SimpleImputer(strategy="mean"),
    "simple-median": lambda: SimpleImputer(strategy="median"),
    "interp-linear": lambda: InterpolationImputer(strategy="linear", extrapolate=True),
    "interp-linear-hold": lambda: InterpolationImputer(
        strategy="linear", extrapolate=False
    ),
    "interp-previous": lambda: InterpolationImputer(strategy="previous"),
    "interp-cubic-hold": lambda: InterpolationImputer(
        strategy="cubic", extrapolate=False
    ),
}

CLASSIFIERS = {
    "minirocket": lambda seed: MiniRocketClassifier(random_state=seed),
    "1nn-euclidean": lambda seed: KNeighborsTimeSeriesClassifier(
        distance="euclidean", n_neighbors=1
    ),
    "catch22": lambda seed: Catch22Classifier(random_state=seed),
    "tsf": lambda seed: TimeSeriesForestClassifier(n_estimators=200, random_state=seed),
}


# --------------------------------------------------------------------------
# Missing-value masks
# --------------------------------------------------------------------------


def _stable_seed(*parts) -> int:
    """Seed that only depends on its arguments (unlike Python's hash)."""
    return zlib.crc32("|".join(map(str, parts)).encode())


def _composition(total: int, n_parts: int, rng, min_part: int) -> np.ndarray:
    """Random split of ``total`` into ``n_parts`` integers >= ``min_part``."""
    free = total - n_parts * min_part
    cuts = np.sort(rng.choice(free + n_parts - 1, size=n_parts - 1, replace=False))
    parts = np.diff(np.concatenate(([-1], cuts, [free + n_parts - 1]))) - 1
    return parts + min_part


def make_series_mask(n_timepoints, scenario, rate, rng, min_observed, max_gaps):
    """Boolean mask of the values to remove from one channel of one series.

    The number of removed values is ``round(rate * n_timepoints)``, capped so
    that at least ``min_observed`` values are kept.

    - "points": values removed independently at random positions.
    - "gaps": 1 to ``max_gaps`` contiguous gaps of random lengths at random
      positions (possibly at the start or the end).
    - "ends": one gap at the start and one at the end of random lengths (one
      of them may be empty), like a truncated recording.
    """
    n_missing = min(round(rate * n_timepoints), n_timepoints - min_observed)
    mask = np.zeros(n_timepoints, dtype=bool)
    if n_missing <= 0:
        return mask
    if scenario == "points":
        mask[rng.choice(n_timepoints, size=n_missing, replace=False)] = True
    elif scenario == "gaps":
        n_observed = n_timepoints - n_missing
        n_gaps = int(rng.integers(1, min(max_gaps, n_missing, n_observed + 1) + 1))
        gaps = _composition(n_missing, n_gaps, rng, min_part=1)
        # Observed runs: before the first gap, between gaps (>= 1 each) and
        # after the last gap.
        between = np.ones(n_gaps + 1, dtype=int)
        between[[0, -1]] = 0
        observed = between + _composition(
            n_observed - (n_gaps - 1), n_gaps + 1, rng, min_part=0
        )
        start = 0
        for g in range(n_gaps):
            start += observed[g]
            mask[start : start + gaps[g]] = True
            start += gaps[g]
    elif scenario == "ends":
        n_start = int(rng.integers(0, n_missing + 1))
        mask[:n_start] = True
        mask[n_timepoints - (n_missing - n_start) :] = True
    else:
        raise ValueError(f"Unknown scenario {scenario!r}.")
    return mask


def make_mask(shape, scenario, rate, seed, min_observed, max_gaps):
    """Mask for a 3D collection, one independent mask per channel and series."""
    rng = np.random.default_rng(seed)
    n_cases, n_channels, n_timepoints = shape
    mask = np.zeros(shape, dtype=bool)
    for i in range(n_cases):
        for j in range(n_channels):
            mask[i, j] = make_series_mask(
                n_timepoints, scenario, rate, rng, min_observed, max_gaps
            )
    return mask


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------


def _pad_with_nan(X):
    """Pad a list of series of shape (n_channels, n_timepoints_i) with NaN.

    The .ts files of some datasets with missing values drop the missing
    values at the end of a series (two test series of MelbournePedestrian
    have 9 and 21 values instead of 24), so aeon loads them as an
    unequal-length collection. Padding restores the missing values.
    """
    if isinstance(X, np.ndarray):
        return X
    n_timepoints = max(x.shape[-1] for x in X)
    X_padded = np.full((len(X), X[0].shape[0], n_timepoints), np.nan)
    for i, x in enumerate(X):
        X_padded[i, :, : x.shape[-1]] = x
    return X_padded


def load_split(name, resample, data_dir, pad_missing_end=False):
    """Load a dataset and resample it (resample 0 is the original split).

    With ``pad_missing_end=True`` (datasets with real missing values), series
    shorter than the others are padded with missing values at the end.
    """
    kwargs = {"extract_path": str(data_dir)} if data_dir is not None else {}
    X_train, y_train = load_classification(name, split="train", **kwargs)
    X_test, y_test = load_classification(name, split="test", **kwargs)
    if pad_missing_end:
        X_train, X_test = _pad_with_nan(X_train), _pad_with_nan(X_test)
        n_timepoints = max(X_train.shape[-1], X_test.shape[-1])
        X_train, X_test = (
            np.pad(
                X,
                ((0, 0), (0, 0), (0, n_timepoints - X.shape[-1])),
                constant_values=np.nan,
            )
            for X in (X_train, X_test)
        )
    if resample > 0:
        X_train, y_train, X_test, y_test = stratified_resample_data(
            X_train, y_train, X_test, y_test, random_state=resample
        )
    if not isinstance(X_train, np.ndarray) or not isinstance(X_test, np.ndarray):
        raise ValueError(f"{name} has unequal-length series, which is unsupported.")
    return (
        X_train.astype(np.float64),
        np.asarray(y_train),
        X_test.astype(np.float64),
        np.asarray(y_test),
    )


def imputation_errors(X_imputed, X_true, mask):
    """Mean absolute and root mean squared errors on the removed values.

    The errors are divided by the standard deviation of each (complete)
    channel, then averaged over all the removed values.
    """
    std = X_true.std(axis=-1, keepdims=True)
    std = np.where(std > 0, std, 1.0)
    err = ((X_imputed - X_true) / std)[mask]
    return float(np.mean(np.abs(err))), float(np.sqrt(np.mean(err**2)))


def evaluate_classifiers(X_train, y_train, X_test, y_test, classifiers, seed):
    """Fit and score each classifier, returning one dict per classifier."""
    rows = []
    for name in classifiers:
        row = {"classifier": name}
        try:
            clf = CLASSIFIERS[name](seed)
            start = time.perf_counter()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                clf.fit(X_train, y_train)
                y_pred = clf.predict(X_test)
            row["fit_predict_time"] = time.perf_counter() - start
            row["accuracy"] = accuracy_score(y_test, y_pred)
            row["balanced_accuracy"] = balanced_accuracy_score(y_test, y_pred)
        except Exception as e:  # keep going, the error is recorded
            row["error"] = f"{type(e).__name__}: {e}"
        rows.append(row)
    return rows


def impute(imputer_name, X):
    """Impute a collection, returning the result and the elapsed time."""
    imputer = IMPUTERS[imputer_name]()
    start = time.perf_counter()
    Xt = imputer.fit_transform(X)
    return Xt, time.perf_counter() - start


def run_task(name, resample, args, real_missing=False):
    """Evaluate one (dataset, resample) and save the results."""
    out_dir = Path(args.results_dir) / name
    out_acc = out_dir / f"resample_{resample}_accuracy.csv"
    out_imp = out_dir / f"resample_{resample}_imputation.csv"
    if out_acc.exists() and not args.overwrite:
        return f"{name} resample {resample}: skipped (already done)"
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()

    try:
        X_train, y_train, X_test, y_test = load_split(
            name, resample, args.data_dir, pad_missing_end=real_missing
        )
    except Exception as e:
        return f"{name} resample {resample}: FAILED to load ({e})"
    meta = {
        "dataset": name,
        "resample": resample,
        "n_train": X_train.shape[0],
        "n_test": X_test.shape[0],
        "n_channels": X_train.shape[1],
        "n_timepoints": X_train.shape[2],
        "n_classes": len(np.unique(y_train)),
    }
    seed = _stable_seed(name, resample)
    acc_rows, imp_rows = [], []

    def add_accuracy(scenario, rate, imputer, X_tr, X_te, impute_time=np.nan):
        for row in evaluate_classifiers(
            X_tr, y_train, X_te, y_test, args.classifiers, seed
        ):
            acc_rows.append(
                {
                    **meta,
                    "scenario": scenario,
                    "rate": rate,
                    "imputer": imputer,
                    "impute_time": impute_time,
                    **row,
                }
            )

    if real_missing:
        rate = float(np.mean(np.concatenate([np.isnan(X_train), np.isnan(X_test)])))
        for imputer in args.imputers:
            try:
                X_tr, t_tr = impute(imputer, X_train)
                X_te, t_te = impute(imputer, X_test)
            except Exception as e:
                acc_rows.append(
                    {
                        **meta,
                        "scenario": "real",
                        "rate": rate,
                        "imputer": imputer,
                        "error": f"{type(e).__name__}: {e}",
                    }
                )
                continue
            add_accuracy("real", rate, imputer, X_tr, X_te, t_tr + t_te)
    else:
        if np.isnan(X_train).any() or np.isnan(X_test).any():
            return f"{name} resample {resample}: FAILED (already has missing values)"
        # Upper bound: the complete data.
        add_accuracy("none", 0.0, "none", X_train, X_test)
        for scenario in args.scenarios:
            for rate in args.rates:
                mask_train = make_mask(
                    X_train.shape,
                    scenario,
                    rate,
                    _stable_seed(name, resample, scenario, rate, "train"),
                    args.min_observed,
                    args.max_gaps,
                )
                mask_test = make_mask(
                    X_test.shape,
                    scenario,
                    rate,
                    _stable_seed(name, resample, scenario, rate, "test"),
                    args.min_observed,
                    args.max_gaps,
                )
                X_train_m, X_test_m = X_train.copy(), X_test.copy()
                X_train_m[mask_train] = np.nan
                X_test_m[mask_test] = np.nan
                actual_rate = float(
                    (mask_train.sum() + mask_test.sum())
                    / (mask_train.size + mask_test.size)
                )
                for imputer in args.imputers:
                    try:
                        X_tr, t_tr = impute(imputer, X_train_m)
                        X_te, t_te = impute(imputer, X_test_m)
                    except Exception as e:
                        imp_rows.append(
                            {
                                **meta,
                                "scenario": scenario,
                                "rate": rate,
                                "actual_rate": actual_rate,
                                "imputer": imputer,
                                "error": f"{type(e).__name__}: {e}",
                            }
                        )
                        continue
                    mae, rmse = imputation_errors(
                        np.concatenate([X_tr, X_te]),
                        np.concatenate([X_train, X_test]),
                        np.concatenate([mask_train, mask_test]),
                    )
                    imp_rows.append(
                        {
                            **meta,
                            "scenario": scenario,
                            "rate": rate,
                            "actual_rate": actual_rate,
                            "imputer": imputer,
                            "nmae": mae,
                            "nrmse": rmse,
                            "impute_time": t_tr + t_te,
                        }
                    )
                    add_accuracy(scenario, rate, imputer, X_tr, X_te, t_tr + t_te)

    pd.DataFrame(imp_rows).to_csv(out_imp, index=False)
    # Written last: its presence marks the task as done.
    pd.DataFrame(acc_rows).to_csv(out_acc, index=False)
    return f"{name} resample {resample}: done in {time.perf_counter() - start:.0f}s"


def _run_task_safe(name, resample, args, real_missing):
    try:
        return run_task(name, resample, args, real_missing)
    except Exception:
        return f"{name} resample {resample}: FAILED\n{traceback.format_exc()}"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--datasets",
        nargs="*",
        default=DEFAULT_DATASETS,
        help="Datasets without missing values (none if the option is given "
        "without names, e.g. to run only the datasets with real missing values).",
    )
    parser.add_argument(
        "--real-missing-datasets", nargs="*", default=REAL_MISSING_DATASETS
    )
    parser.add_argument(
        "--no-real-missing",
        action="store_true",
        help="Skip the datasets with real missing values.",
    )
    parser.add_argument(
        "--resamples",
        type=int,
        default=10,
        help="Number of resamples (0 is the original train/test split).",
    )
    parser.add_argument(
        "--scenarios", nargs="+", default=list(SCENARIOS), choices=SCENARIOS
    )
    parser.add_argument("--rates", nargs="+", type=float, default=list(DEFAULT_RATES))
    parser.add_argument(
        "--imputers", nargs="+", default=list(IMPUTERS), choices=list(IMPUTERS)
    )
    parser.add_argument(
        "--classifiers", nargs="+", default=list(CLASSIFIERS), choices=list(CLASSIFIERS)
    )
    parser.add_argument(
        "--min-observed",
        type=int,
        default=4,
        help="Minimum number of values kept in each series (4 for cubic splines).",
    )
    parser.add_argument(
        "--max-gaps",
        type=int,
        default=3,
        help="Maximum number of gaps per series ('gaps' scenario).",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="Where the datasets are downloaded (default: aeon's own folder).",
    )
    parser.add_argument("--results-dir", default="results")
    parser.add_argument(
        "--n-jobs",
        type=int,
        default=1,
        help="Number of (dataset, resample) tasks run in parallel.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Recompute the tasks that are already done.",
    )
    args = parser.parse_args(argv)
    for rate in args.rates:
        if not 0 < rate < 1:
            parser.error(f"Rates must be in (0, 1), got {rate}.")
    return args


def save_environment(args):
    """Record the versions, machine and arguments of the run."""
    packages = ["aeon", "numpy", "scipy", "scikit-learn", "numba", "pandas", "joblib"]
    versions = {}
    for package in packages:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    try:  # commit of aeon when installed from git (PEP 610)
        url = json.loads(
            importlib.metadata.distribution("aeon").read_text("direct_url.json")
        )
        versions["aeon_source"] = url.get("url")
        versions["aeon_commit"] = url.get("vcs_info", {}).get("commit_id")
    except (TypeError, ValueError, FileNotFoundError):
        pass
    environment = {
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "cpu_count": os.cpu_count(),
        "packages": versions,
        "arguments": vars(args),
    }
    path = Path(args.results_dir) / "environment.json"
    if path.exists():  # keep the record of earlier runs (e.g. the main run)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        path = path.with_name(f"environment-{stamp}.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(environment, indent=2) + "\n")


def main(argv=None):
    args = parse_args(argv)
    save_environment(args)
    if args.data_dir is not None:
        Path(args.data_dir).mkdir(parents=True, exist_ok=True)
    real = [] if args.no_real_missing else args.real_missing_datasets
    tasks = [(d, r, False) for d in args.datasets for r in range(args.resamples)]
    tasks += [(d, r, True) for d in real for r in range(args.resamples)]

    # Download each dataset once before running the tasks in parallel.
    for name in dict.fromkeys(args.datasets + real):
        try:
            load_split(name, 0, args.data_dir, pad_missing_end=name in real)
        except Exception as e:
            print(f"{name}: could not be loaded ({e})")

    print(f"Running {len(tasks)} tasks with n_jobs={args.n_jobs}", flush=True)
    for message in Parallel(n_jobs=args.n_jobs, return_as="generator_unordered")(
        delayed(_run_task_safe)(name, resample, args, real_missing)
        for name, resample, real_missing in tasks
    ):
        print(message, flush=True)


if __name__ == "__main__":
    main()
