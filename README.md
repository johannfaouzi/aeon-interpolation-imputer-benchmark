# Benchmark: InterpolationImputer vs SimpleImputer in aeon

This repository measures the added value of `InterpolationImputer`, proposed for [aeon](https://github.com/aeon-toolkit/aeon) in PR #XXXX, over aeon's existing `SimpleImputer`.

`InterpolationImputer` is a port of `pyts.preprocessing.InterpolationImputer`. It imputes each channel of each series from its observed values and their positions in time (linear, spline, previous, next or nearest). `SimpleImputer` replaces every missing value of a channel with one value, such as the mean or the median.

## Reproducing the results

The benchmark tests the exact code of the pull request: `requirements.txt` installs aeon from the PR branch, pinned to a commit. The other dependencies are pinned to the versions used for the results. The results were obtained with Python 3.13.

```bash
python -m venv .venv && source .venv/bin/activate
make install   # pip install -r requirements.txt
make test      # aeon's InterpolationImputer gives the same values as pyts
make quick     # a few minutes, to check that everything runs
```

Then, depending on the time available:

```bash
make analyze                    # seconds: rebuild report/ from the committed results/
make dataset DATASET=Coffee     # minutes: re-run one dataset and compare with results/
make full N_JOBS=8              # hours: re-run everything (an interrupted run resumes)
```

`results/` contains the raw results of the reported run: one CSV file per dataset and resample. `results/environment.json` records the package versions, the aeon commit, the machine and the arguments. Without Make, the commands are in the `Makefile`, and `python benchmark.py --help` lists every option.

The datasets are downloaded by aeon from the UCR/UEA archive on first use.

## Design

- **Datasets:** 27 univariate, equal-length UCR datasets with 15 to 2844 time points. The 4 UCR datasets with real missing values are also used: DodgerLoopDay, DodgerLoopGame, DodgerLoopWeekend and MelbournePedestrian.
- **Resamples:** 10. Resample 0 is the original train/test split, and the others come from aeon's `stratified_resample_data`.
- **Missing values:** removed from both the train and the test set. Each series loses `round(rate * n_timepoints)` values, and at least 4 values are kept. The masks are seeded from the dataset, resample, scenario and rate, so they are the same for every imputer (a paired comparison) and on every machine. The rates are 5, 10, 20, 40 and 60%, with three scenarios:
  - `points`: values removed at random positions;
  - `gaps`: 1 to 3 contiguous gaps of random lengths;
  - `ends`: a gap at the start and/or the end, like a truncated recording.
- **Imputers:**
  - `SimpleImputer`: mean and median;
  - `InterpolationImputer`: linear with extrapolation at the ends, linear holding the boundary values (`extrapolate=False`), previous (forward fill), and cubic holding the boundary values.
- **Metrics:**
  - the imputation error (MAE and RMSE) on the removed values, divided by the standard deviation of each series;
  - the test accuracy of MiniRocket, 1-NN with Euclidean distance, Catch22 and TSF;
  - the accuracy on the complete data, as an upper bound.
- **Comparison:** each interpolation strategy is compared with the better of the two `SimpleImputer` strategies on each dataset. The tables report wins/ties/losses and two-sided Wilcoxon signed-rank tests across datasets, and the critical difference diagrams use `aeon.visualisation.plot_critical_difference`.

## Results

<!-- Summary of report/report.md and the main figures, once the full run is done. -->
