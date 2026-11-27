"""Summarize the results of ``benchmark.py``.

Writes to the output folder:

- ``report.md``: summary tables (imputation error, accuracy, comparisons of
  each interpolation strategy with the best SimpleImputer strategy, real
  missing values).
- ``imputation_error.png`` and ``accuracy_<classifier>.png``: error and
  accuracy against the missing rate, one panel per scenario.
- ``cd_<metric>_<classifier>_<scenario>_<rate>.png``: critical difference
  diagrams across datasets.
- ``imputation_per_dataset.csv`` and ``accuracy_per_dataset.csv``: the
  results averaged over the resamples.

Example::

    python analyze.py --results-dir results --output-dir report
"""

import argparse
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import wilcoxon  # noqa: E402

SIMPLE = ("simple-mean", "simple-median")


def load_results(results_dir):
    """Concatenate the CSV files written by benchmark.py."""
    results_dir = Path(results_dir)
    frames = {"accuracy": [], "imputation": []}
    for kind in frames:
        for path in sorted(results_dir.glob(f"*/resample_*_{kind}.csv")):
            if path.stat().st_size > 1:
                try:
                    frames[kind].append(pd.read_csv(path))
                except pd.errors.EmptyDataError:
                    pass
    acc = pd.concat(frames["accuracy"], ignore_index=True)
    imp = (
        pd.concat(frames["imputation"], ignore_index=True)
        if frames["imputation"]
        else pd.DataFrame()
    )
    return acc, imp


def report_errors(df, name):
    """Lines describing the failed runs, if any."""
    if "error" not in df or df["error"].isna().all():
        return []
    failed = df[df["error"].notna()]
    lines = [f"\n**{len(failed)} failed {name} runs** (excluded from the tables):\n"]
    for (dataset, imputer, error), group in failed.groupby(
        ["dataset", "imputer", "error"], dropna=False
    ):
        lines.append(f"- {dataset}, {imputer} ({len(group)} runs): {error}")
    return lines


def per_dataset(df, value, keys):
    """Average a metric over the resamples."""
    return df.groupby(keys + ["dataset"], dropna=False)[value].mean().reset_index()


def compare_with_simple(table, value, keys, higher_is_better):
    """Compare each imputer with the best SimpleImputer strategy, per dataset.

    The best of "simple-mean" and "simple-median" is chosen per dataset (a
    strong baseline). Returns wins/ties/losses and the p-value of a two-sided
    Wilcoxon signed-rank test across datasets.
    """
    rows = []
    for group_key, group in table.groupby(keys, dropna=False):
        wide = group.pivot(index="dataset", columns="imputer", values=value)
        present = [s for s in SIMPLE if s in wide]
        if not present:
            continue
        best = (
            wide[present].max(axis=1) if higher_is_better else wide[present].min(axis=1)
        )
        for imputer in wide.columns:
            if imputer in SIMPLE:
                continue
            pair = pd.concat([wide[imputer], best], axis=1).dropna()
            diff = pair.iloc[:, 0] - pair.iloc[:, 1]
            if not higher_is_better:
                diff = -diff
            wins, losses = int((diff > 1e-12).sum()), int((diff < -1e-12).sum())
            ties = len(diff) - wins - losses
            p = np.nan
            if wins + losses > 0:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    p = wilcoxon(diff, zero_method="zsplit").pvalue
            group_key = group_key if isinstance(group_key, tuple) else (group_key,)
            rows.append(
                {
                    **dict(zip(keys, group_key, strict=True)),
                    "imputer": imputer,
                    "n_datasets": len(diff),
                    "mean_improvement": diff.mean(),
                    "wins/ties/losses": f"{wins}/{ties}/{losses}",
                    "p_value": p,
                }
            )
    return pd.DataFrame(rows)


def average_table(table, value, index, columns="imputer"):
    """Mean across datasets, one column per imputer."""
    return table.pivot_table(index=index, columns=columns, values=value, aggfunc="mean")


def to_markdown(df, floatfmt=".3f"):
    df = df.reset_index()
    df.columns.name = None
    return df.to_markdown(index=False, floatfmt=floatfmt)


def plot_lines(table, value, by, title, path, baseline=None, log=False):
    """Metric (mean across datasets) against the rate, one panel per scenario."""
    scenarios = [s for s in ("points", "gaps", "ends") if s in set(table.scenario)]
    fig, axes = plt.subplots(
        1,
        len(scenarios),
        figsize=(4.5 * len(scenarios), 3.8),
        sharey=True,
        squeeze=False,
    )
    means = table.groupby(["scenario", by, "rate"])[value].mean().reset_index()
    for ax, scenario in zip(axes[0], scenarios, strict=True):
        sub = means[means.scenario == scenario]
        for name, line in sub.groupby(by):
            style = "--" if name in SIMPLE else "-"
            ax.plot(line.rate, line[value], style, marker="o", label=name)
        if baseline is not None:
            ax.axhline(baseline, color="black", linestyle=":", label="no missing")
        ax.set_title(scenario)
        ax.set_xlabel("missing rate")
        if log:
            ax.set_yscale("log")
        ax.grid(alpha=0.3)
    axes[0, 0].set_ylabel(value)
    axes[0, -1].legend(fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_cd(table, value, lower_better, title, path):
    """Critical difference diagram across datasets."""
    from aeon.visualisation import plot_critical_difference

    wide = table.pivot(index="dataset", columns="imputer", values=value).dropna()
    if wide.shape[0] < 2 or wide.shape[1] < 2:
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fig, ax = plot_critical_difference(
            wide.to_numpy(), list(wide.columns), lower_better=lower_better
        )
    ax.set_title(title, fontsize=9)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--results-dir", default="results")
    parser.add_argument("--output-dir", default="report")
    parser.add_argument(
        "--cd-rates",
        nargs="*",
        type=float,
        default=[0.2],
        help="Missing rates for which critical difference diagrams are drawn.",
    )
    args = parser.parse_args(argv)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    acc, imp = load_results(args.results_dir)
    lines = ["# InterpolationImputer vs SimpleImputer\n"]
    datasets = sorted(set(acc.dataset))
    lines.append(
        f"{len(datasets)} datasets, {acc['resample'].nunique()} resamples, "
        f"classifiers: {', '.join(sorted(acc.classifier.dropna().unique()))}.\n"
    )
    lines += report_errors(imp, "imputation") + report_errors(acc, "classification")

    acc_ok = acc[acc.accuracy.notna()] if "accuracy" in acc else acc.iloc[:0]
    synthetic = acc_ok[~acc_ok.scenario.isin(["none", "real"])]
    full = acc_ok[acc_ok.scenario == "none"]
    real = acc_ok[acc_ok.scenario == "real"]

    # Imputation error
    if not imp.empty and "nrmse" in imp:
        imp_ok = imp[imp.nrmse.notna()]
        imp_ds = per_dataset(imp_ok, "nrmse", ["scenario", "rate", "imputer"])
        imp_ds = imp_ds.merge(
            per_dataset(imp_ok, "nmae", ["scenario", "rate", "imputer"])
        )
        imp_ds.to_csv(out / "imputation_per_dataset.csv", index=False)
        lines.append("\n## Imputation error\n")
        lines.append(
            "Root mean squared error on the removed values, in units of the "
            "standard deviation of each series, averaged over the datasets "
            "(lower is better).\n"
        )
        lines.append(to_markdown(average_table(imp_ds, "nrmse", ["scenario", "rate"])))
        lines.append("\nAverage rank across datasets (1 is best):\n")
        imp_ds["rank"] = imp_ds.groupby(["scenario", "rate", "dataset"]).nrmse.rank()
        lines.append(
            to_markdown(
                average_table(imp_ds, "rank", ["scenario", "rate"]), floatfmt=".2f"
            )
        )
        cmp = compare_with_simple(
            imp_ds, "nrmse", ["scenario", "rate"], higher_is_better=False
        )
        lines.append(
            "\nEach interpolation strategy vs the best SimpleImputer strategy "
            "of each dataset (improvement = decrease in normalized RMSE; "
            "Wilcoxon signed-rank test across datasets):\n"
        )
        lines.append(to_markdown(cmp.set_index(["scenario", "rate", "imputer"])))
        plot_lines(
            imp_ds,
            "nrmse",
            "imputer",
            "Imputation error (mean across datasets)",
            out / "imputation_error.png",
            log=True,
        )
        for scenario in sorted(set(imp_ds.scenario)):
            for rate in args.cd_rates:
                sub = imp_ds[
                    (imp_ds.scenario == scenario) & np.isclose(imp_ds.rate, rate)
                ]
                plot_cd(
                    sub,
                    "nrmse",
                    True,
                    f"Imputation RMSE, {scenario}, rate {rate}",
                    out / f"cd_nrmse_{scenario}_{rate}.png",
                )

    # Accuracy
    if not synthetic.empty:
        acc_ds = per_dataset(
            synthetic, "accuracy", ["classifier", "scenario", "rate", "imputer"]
        )
        acc_ds.to_csv(out / "accuracy_per_dataset.csv", index=False)
        full_ds = per_dataset(full, "accuracy", ["classifier"])
        lines.append("\n## Classification accuracy\n")
        for clf in sorted(set(acc_ds.classifier)):
            sub = acc_ds[acc_ds.classifier == clf]
            baseline = full_ds[full_ds.classifier == clf].accuracy.mean()
            lines.append(f"\n### {clf}\n")
            lines.append(
                f"Mean accuracy across datasets without missing values: "
                f"{baseline:.3f}.\n"
            )
            lines.append(
                to_markdown(average_table(sub, "accuracy", ["scenario", "rate"]))
            )
            cmp = compare_with_simple(
                sub, "accuracy", ["scenario", "rate"], higher_is_better=True
            )
            lines.append(
                "\nEach interpolation strategy vs the best SimpleImputer "
                "strategy of each dataset (improvement = increase in "
                "accuracy):\n"
            )
            lines.append(to_markdown(cmp.set_index(["scenario", "rate", "imputer"])))
            plot_lines(
                sub,
                "accuracy",
                "imputer",
                f"{clf}: accuracy (mean across datasets)",
                out / f"accuracy_{clf}.png",
                baseline=baseline,
            )
            for scenario in sorted(set(sub.scenario)):
                for rate in args.cd_rates:
                    s = sub[(sub.scenario == scenario) & np.isclose(sub.rate, rate)]
                    plot_cd(
                        s,
                        "accuracy",
                        False,
                        f"{clf} accuracy, {scenario}, rate {rate}",
                        out / f"cd_accuracy_{clf}_{scenario}_{rate}.png",
                    )

    # Real missing values
    if not real.empty:
        real_ds = per_dataset(real, "accuracy", ["classifier", "imputer"])
        lines.append("\n## Datasets with real missing values\n")
        rates = real.groupby("dataset").rate.first()
        lines.append(
            "Missing rates: "
            + ", ".join(f"{d} {r:.1%}" for d, r in rates.items())
            + ".\n"
        )
        lines.append(
            to_markdown(average_table(real_ds, "accuracy", ["dataset", "classifier"]))
        )

    (out / "report.md").write_text("\n".join(lines) + "\n")
    print(f"Report written to {out / 'report.md'}")


if __name__ == "__main__":
    main()
