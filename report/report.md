# InterpolationImputer vs SimpleImputer

31 datasets, 10 resamples, classifiers: 1nn-euclidean, catch22, minirocket, tsf.


## Imputation error

Root mean squared error on the removed values, in units of the standard deviation of each series, averaged over the datasets (lower is better).

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |  0.050 |               0.664 |           4.677 |                0.664 |             0.664 |         1.112 |           1.133 |
| ends       |  0.100 |               0.790 |          10.053 |                0.790 |             0.790 |         1.103 |           1.131 |
| ends       |  0.200 |               1.039 |          22.541 |                1.039 |             1.039 |         1.115 |           1.145 |
| ends       |  0.400 |               1.259 |          44.931 |                1.259 |             1.259 |         1.154 |           1.180 |
| ends       |  0.600 |               1.357 |          65.391 |                1.357 |             1.357 |         1.197 |           1.235 |
| gaps       |  0.050 |               3.126 |           0.572 |                0.528 |             0.742 |         1.021 |           1.068 |
| gaps       |  0.100 |               6.343 |           0.759 |                0.646 |             0.902 |         1.041 |           1.089 |
| gaps       |  0.200 |              16.873 |           1.370 |                0.798 |             1.097 |         1.070 |           1.122 |
| gaps       |  0.400 |             146.252 |           3.072 |                0.999 |             1.279 |         1.112 |           1.173 |
| gaps       |  0.600 |             521.281 |           4.143 |                1.109 |             1.339 |         1.149 |           1.214 |
| points     |  0.050 |               0.415 |           0.352 |                0.343 |             0.454 |         1.010 |           1.061 |
| points     |  0.100 |               0.423 |           0.359 |                0.348 |             0.462 |         1.010 |           1.061 |
| points     |  0.200 |               0.443 |           0.371 |                0.358 |             0.480 |         1.011 |           1.063 |
| points     |  0.400 |               0.508 |           0.414 |                0.386 |             0.526 |         1.013 |           1.066 |
| points     |  0.600 |               0.638 |           0.489 |                0.429 |             0.595 |         1.017 |           1.070 |

Average rank across datasets (1 is best):

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |   0.05 |                2.78 |            4.07 |                 2.78 |              2.78 |          4.15 |            4.44 |
| ends       |   0.10 |                2.59 |            4.70 |                 2.59 |              2.59 |          4.00 |            4.52 |
| ends       |   0.20 |                3.07 |            5.48 |                 3.07 |              3.07 |          2.89 |            3.41 |
| ends       |   0.40 |                3.37 |            6.00 |                 3.37 |              3.37 |          2.26 |            2.63 |
| ends       |   0.60 |                3.44 |            6.00 |                 3.44 |              3.44 |          1.93 |            2.74 |
| gaps       |   0.05 |                3.67 |            2.35 |                 1.87 |              3.93 |          4.19 |            5.00 |
| gaps       |   0.10 |                4.22 |            2.50 |                 1.80 |              3.85 |          4.00 |            4.63 |
| gaps       |   0.20 |                4.96 |            3.04 |                 1.67 |              4.07 |          3.30 |            3.96 |
| gaps       |   0.40 |                5.67 |            3.96 |                 1.81 |              3.96 |          2.37 |            3.22 |
| gaps       |   0.60 |                6.00 |            4.41 |                 2.07 |              3.81 |          1.85 |            2.85 |
| points     |   0.05 |                2.81 |            2.33 |                 1.93 |              3.96 |          4.48 |            5.48 |
| points     |   0.10 |                2.85 |            2.37 |                 1.85 |              3.96 |          4.48 |            5.48 |
| points     |   0.20 |                2.85 |            2.41 |                 1.81 |              3.96 |          4.48 |            5.48 |
| points     |   0.40 |                2.93 |            2.41 |                 1.81 |              3.96 |          4.44 |            5.44 |
| points     |   0.60 |                2.96 |            2.41 |                 1.93 |              3.85 |          4.44 |            5.41 |

Each interpolation strategy vs the best SimpleImputer strategy of each dataset (improvement = decrease in normalized RMSE; Wilcoxon signed-rank test across datasets):

| scenario   |   rate | imputer            |   n_datasets |   mean_improvement | wins/ties/losses   |   p_value |
|:-----------|-------:|:-------------------|-------------:|-------------------:|:-------------------|----------:|
| ends       |  0.050 | interp-cubic-hold  |           27 |              0.418 | 21/0/6             |     0.001 |
| ends       |  0.050 | interp-linear      |           27 |             -3.595 | 11/0/16            |     0.185 |
| ends       |  0.050 | interp-linear-hold |           27 |              0.418 | 21/0/6             |     0.001 |
| ends       |  0.050 | interp-previous    |           27 |              0.418 | 21/0/6             |     0.001 |
| ends       |  0.100 | interp-cubic-hold  |           27 |              0.290 | 21/0/6             |     0.006 |
| ends       |  0.100 | interp-linear      |           27 |             -8.973 | 10/0/17            |     0.002 |
| ends       |  0.100 | interp-linear-hold |           27 |              0.290 | 21/0/6             |     0.006 |
| ends       |  0.100 | interp-previous    |           27 |              0.290 | 21/0/6             |     0.006 |
| ends       |  0.200 | interp-cubic-hold  |           27 |              0.051 | 13/0/14            |     0.841 |
| ends       |  0.200 | interp-linear      |           27 |            -21.451 | 3/0/24             |     0.000 |
| ends       |  0.200 | interp-linear-hold |           27 |              0.051 | 13/0/14            |     0.841 |
| ends       |  0.200 | interp-previous    |           27 |              0.051 | 13/0/14            |     0.841 |
| ends       |  0.400 | interp-cubic-hold  |           27 |             -0.123 | 8/0/19             |     0.010 |
| ends       |  0.400 | interp-linear      |           27 |            -43.795 | 0/0/27             |     0.000 |
| ends       |  0.400 | interp-linear-hold |           27 |             -0.123 | 8/0/19             |     0.010 |
| ends       |  0.400 | interp-previous    |           27 |             -0.123 | 8/0/19             |     0.010 |
| ends       |  0.600 | interp-cubic-hold  |           27 |             -0.174 | 6/0/21             |     0.001 |
| ends       |  0.600 | interp-linear      |           27 |            -64.208 | 0/0/27             |     0.000 |
| ends       |  0.600 | interp-linear-hold |           27 |             -0.174 | 6/0/21             |     0.001 |
| ends       |  0.600 | interp-previous    |           27 |             -0.174 | 6/0/21             |     0.001 |
| gaps       |  0.050 | interp-cubic-hold  |           27 |             -2.106 | 17/0/10            |     0.562 |
| gaps       |  0.050 | interp-linear      |           27 |              0.448 | 23/0/4             |     0.000 |
| gaps       |  0.050 | interp-linear-hold |           27 |              0.492 | 23/0/4             |     0.000 |
| gaps       |  0.050 | interp-previous    |           27 |              0.278 | 20/0/7             |     0.001 |
| gaps       |  0.100 | interp-cubic-hold  |           27 |             -5.304 | 13/0/14            |     0.279 |
| gaps       |  0.100 | interp-linear      |           27 |              0.280 | 22/0/5             |     0.010 |
| gaps       |  0.100 | interp-linear-hold |           27 |              0.393 | 22/0/5             |     0.000 |
| gaps       |  0.100 | interp-previous    |           27 |              0.136 | 19/0/8             |     0.034 |
| gaps       |  0.200 | interp-cubic-hold  |           27 |            -15.807 | 8/0/19             |     0.002 |
| gaps       |  0.200 | interp-linear      |           27 |             -0.305 | 16/0/11            |     0.290 |
| gaps       |  0.200 | interp-linear-hold |           27 |              0.268 | 20/0/7             |     0.001 |
| gaps       |  0.200 | interp-previous    |           27 |             -0.032 | 12/0/15            |     0.530 |
| gaps       |  0.400 | interp-cubic-hold  |           27 |           -145.145 | 2/0/25             |     0.000 |
| gaps       |  0.400 | interp-linear      |           27 |             -1.965 | 9/0/18             |     0.001 |
| gaps       |  0.400 | interp-linear-hold |           27 |              0.108 | 16/0/11            |     0.065 |
| gaps       |  0.400 | interp-previous    |           27 |             -0.172 | 5/0/22             |     0.000 |
| gaps       |  0.600 | interp-cubic-hold  |           27 |           -520.135 | 0/0/27             |     0.000 |
| gaps       |  0.600 | interp-linear      |           27 |             -2.997 | 4/0/23             |     0.000 |
| gaps       |  0.600 | interp-linear-hold |           27 |              0.036 | 12/0/15            |     0.628 |
| gaps       |  0.600 | interp-previous    |           27 |             -0.193 | 4/0/23             |     0.000 |
| points     |  0.050 | interp-cubic-hold  |           27 |              0.595 | 23/0/4             |     0.000 |
| points     |  0.050 | interp-linear      |           27 |              0.658 | 24/0/3             |     0.000 |
| points     |  0.050 | interp-linear-hold |           27 |              0.667 | 24/0/3             |     0.000 |
| points     |  0.050 | interp-previous    |           27 |              0.556 | 23/0/4             |     0.000 |
| points     |  0.100 | interp-cubic-hold  |           27 |              0.588 | 23/0/4             |     0.000 |
| points     |  0.100 | interp-linear      |           27 |              0.651 | 24/0/3             |     0.000 |
| points     |  0.100 | interp-linear-hold |           27 |              0.662 | 24/0/3             |     0.000 |
| points     |  0.100 | interp-previous    |           27 |              0.548 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-cubic-hold  |           27 |              0.568 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-linear      |           27 |              0.640 | 24/0/3             |     0.000 |
| points     |  0.200 | interp-linear-hold |           27 |              0.652 | 24/0/3             |     0.000 |
| points     |  0.200 | interp-previous    |           27 |              0.530 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-cubic-hold  |           27 |              0.504 | 22/0/5             |     0.000 |
| points     |  0.400 | interp-linear      |           27 |              0.598 | 24/0/3             |     0.000 |
| points     |  0.400 | interp-linear-hold |           27 |              0.627 | 24/0/3             |     0.000 |
| points     |  0.400 | interp-previous    |           27 |              0.487 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-cubic-hold  |           27 |              0.379 | 22/0/5             |     0.011 |
| points     |  0.600 | interp-linear      |           27 |              0.528 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-linear-hold |           27 |              0.587 | 24/0/3             |     0.000 |
| points     |  0.600 | interp-previous    |           27 |              0.421 | 23/0/4             |     0.000 |

## Classification accuracy


### 1nn-euclidean

Mean accuracy across datasets without missing values: 0.779.

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |  0.050 |               0.759 |           0.739 |                0.759 |             0.759 |         0.728 |           0.728 |
| ends       |  0.100 |               0.742 |           0.697 |                0.742 |             0.742 |         0.708 |           0.708 |
| ends       |  0.200 |               0.700 |           0.605 |                0.700 |             0.700 |         0.683 |           0.686 |
| ends       |  0.400 |               0.634 |           0.504 |                0.634 |             0.634 |         0.633 |           0.634 |
| ends       |  0.600 |               0.564 |           0.458 |                0.564 |             0.564 |         0.572 |           0.574 |
| gaps       |  0.050 |               0.744 |           0.763 |                0.763 |             0.752 |         0.721 |           0.719 |
| gaps       |  0.100 |               0.715 |           0.739 |                0.740 |             0.713 |         0.679 |           0.681 |
| gaps       |  0.200 |               0.639 |           0.687 |                0.688 |             0.653 |         0.640 |           0.635 |
| gaps       |  0.400 |               0.523 |           0.593 |                0.597 |             0.560 |         0.576 |           0.575 |
| gaps       |  0.600 |               0.472 |           0.541 |                0.546 |             0.523 |         0.532 |           0.534 |
| points     |  0.050 |               0.765 |           0.770 |                0.771 |             0.767 |         0.736 |           0.732 |
| points     |  0.100 |               0.760 |           0.766 |                0.767 |             0.762 |         0.719 |           0.711 |
| points     |  0.200 |               0.754 |           0.762 |                0.763 |             0.755 |         0.688 |           0.682 |
| points     |  0.400 |               0.738 |           0.750 |                0.753 |             0.734 |         0.630 |           0.627 |
| points     |  0.600 |               0.708 |           0.721 |                0.725 |             0.700 |         0.566 |           0.569 |

Each interpolation strategy vs the best SimpleImputer strategy of each dataset (improvement = increase in accuracy):

| scenario   |   rate | imputer            |   n_datasets |   mean_improvement | wins/ties/losses   |   p_value |
|:-----------|-------:|:-------------------|-------------:|-------------------:|:-------------------|----------:|
| ends       |  0.050 | interp-cubic-hold  |           27 |              0.029 | 16/1/10            |     0.175 |
| ends       |  0.050 | interp-linear      |           27 |              0.008 | 13/0/14            |     0.972 |
| ends       |  0.050 | interp-linear-hold |           27 |              0.029 | 16/1/10            |     0.175 |
| ends       |  0.050 | interp-previous    |           27 |              0.029 | 16/1/10            |     0.175 |
| ends       |  0.100 | interp-cubic-hold  |           27 |              0.030 | 17/0/10            |     0.052 |
| ends       |  0.100 | interp-linear      |           27 |             -0.015 | 12/0/15            |     0.562 |
| ends       |  0.100 | interp-linear-hold |           27 |              0.030 | 17/0/10            |     0.052 |
| ends       |  0.100 | interp-previous    |           27 |              0.030 | 17/0/10            |     0.052 |
| ends       |  0.200 | interp-cubic-hold  |           27 |              0.010 | 17/0/10            |     0.248 |
| ends       |  0.200 | interp-linear      |           27 |             -0.085 | 7/0/20             |     0.001 |
| ends       |  0.200 | interp-linear-hold |           27 |              0.010 | 17/0/10            |     0.248 |
| ends       |  0.200 | interp-previous    |           27 |              0.010 | 17/0/10            |     0.248 |
| ends       |  0.400 | interp-cubic-hold  |           27 |             -0.004 | 12/0/15            |     0.768 |
| ends       |  0.400 | interp-linear      |           27 |             -0.134 | 2/0/25             |     0.000 |
| ends       |  0.400 | interp-linear-hold |           27 |             -0.004 | 12/0/15            |     0.768 |
| ends       |  0.400 | interp-previous    |           27 |             -0.004 | 12/0/15            |     0.768 |
| ends       |  0.600 | interp-cubic-hold  |           27 |             -0.014 | 13/0/14            |     0.301 |
| ends       |  0.600 | interp-linear      |           27 |             -0.121 | 2/0/25             |     0.000 |
| ends       |  0.600 | interp-linear-hold |           27 |             -0.014 | 13/0/14            |     0.301 |
| ends       |  0.600 | interp-previous    |           27 |             -0.014 | 13/0/14            |     0.301 |
| gaps       |  0.050 | interp-cubic-hold  |           27 |              0.021 | 19/0/8             |     0.069 |
| gaps       |  0.050 | interp-linear      |           27 |              0.040 | 21/0/6             |     0.000 |
| gaps       |  0.050 | interp-linear-hold |           27 |              0.040 | 21/1/5             |     0.000 |
| gaps       |  0.050 | interp-previous    |           27 |              0.029 | 19/1/7             |     0.016 |
| gaps       |  0.100 | interp-cubic-hold  |           27 |              0.031 | 17/0/10            |     0.141 |
| gaps       |  0.100 | interp-linear      |           27 |              0.055 | 21/0/6             |     0.001 |
| gaps       |  0.100 | interp-linear-hold |           27 |              0.056 | 21/0/6             |     0.001 |
| gaps       |  0.100 | interp-previous    |           27 |              0.029 | 17/0/10            |     0.030 |
| gaps       |  0.200 | interp-cubic-hold  |           27 |             -0.005 | 14/0/13            |     0.822 |
| gaps       |  0.200 | interp-linear      |           27 |              0.043 | 16/0/11            |     0.013 |
| gaps       |  0.200 | interp-linear-hold |           27 |              0.045 | 16/0/11            |     0.010 |
| gaps       |  0.200 | interp-previous    |           27 |              0.009 | 14/1/12            |     0.470 |
| gaps       |  0.400 | interp-cubic-hold  |           27 |             -0.059 | 9/0/18             |     0.032 |
| gaps       |  0.400 | interp-linear      |           27 |              0.011 | 13/1/13            |     0.494 |
| gaps       |  0.400 | interp-linear-hold |           27 |              0.015 | 15/0/12            |     0.324 |
| gaps       |  0.400 | interp-previous    |           27 |             -0.022 | 9/0/18             |     0.032 |
| gaps       |  0.600 | interp-cubic-hold  |           27 |             -0.067 | 9/0/18             |     0.001 |
| gaps       |  0.600 | interp-linear      |           27 |              0.002 | 12/0/15            |     0.804 |
| gaps       |  0.600 | interp-linear-hold |           27 |              0.008 | 14/0/13            |     0.455 |
| gaps       |  0.600 | interp-previous    |           27 |             -0.016 | 11/0/16            |     0.234 |
| points     |  0.050 | interp-cubic-hold  |           27 |              0.028 | 20/1/6             |     0.009 |
| points     |  0.050 | interp-linear      |           27 |              0.033 | 21/1/5             |     0.001 |
| points     |  0.050 | interp-linear-hold |           27 |              0.033 | 21/1/5             |     0.001 |
| points     |  0.050 | interp-previous    |           27 |              0.030 | 19/1/7             |     0.004 |
| points     |  0.100 | interp-cubic-hold  |           27 |              0.040 | 19/0/8             |     0.004 |
| points     |  0.100 | interp-linear      |           27 |              0.046 | 20/0/7             |     0.000 |
| points     |  0.100 | interp-linear-hold |           27 |              0.047 | 21/0/6             |     0.000 |
| points     |  0.100 | interp-previous    |           27 |              0.042 | 20/0/7             |     0.002 |
| points     |  0.200 | interp-cubic-hold  |           27 |              0.064 | 20/0/7             |     0.002 |
| points     |  0.200 | interp-linear      |           27 |              0.073 | 22/0/5             |     0.000 |
| points     |  0.200 | interp-linear-hold |           27 |              0.073 | 22/0/5             |     0.000 |
| points     |  0.200 | interp-previous    |           27 |              0.066 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-cubic-hold  |           27 |              0.103 | 21/0/6             |     0.000 |
| points     |  0.400 | interp-linear      |           27 |              0.115 | 22/0/5             |     0.000 |
| points     |  0.400 | interp-linear-hold |           27 |              0.118 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-previous    |           27 |              0.099 | 22/1/4             |     0.000 |
| points     |  0.600 | interp-cubic-hold  |           27 |              0.131 | 21/0/6             |     0.000 |
| points     |  0.600 | interp-linear      |           27 |              0.145 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-linear-hold |           27 |              0.148 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-previous    |           27 |              0.124 | 22/0/5             |     0.000 |

### catch22

Mean accuracy across datasets without missing values: 0.823.

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |  0.050 |               0.813 |           0.790 |                0.813 |             0.813 |         0.801 |           0.805 |
| ends       |  0.100 |               0.804 |           0.765 |                0.804 |             0.804 |         0.790 |           0.794 |
| ends       |  0.200 |               0.780 |           0.709 |                0.780 |             0.780 |         0.765 |           0.770 |
| ends       |  0.400 |               0.719 |           0.603 |                0.719 |             0.719 |         0.712 |           0.718 |
| ends       |  0.600 |               0.640 |           0.533 |                0.640 |             0.640 |         0.635 |           0.642 |
| gaps       |  0.050 |               0.791 |           0.804 |                0.804 |             0.796 |         0.764 |           0.769 |
| gaps       |  0.100 |               0.762 |           0.783 |                0.784 |             0.759 |         0.740 |           0.746 |
| gaps       |  0.200 |               0.708 |           0.744 |                0.744 |             0.711 |         0.698 |           0.699 |
| gaps       |  0.400 |               0.594 |           0.658 |                0.661 |             0.617 |         0.624 |           0.628 |
| gaps       |  0.600 |               0.526 |           0.599 |                0.606 |             0.573 |         0.590 |           0.594 |
| points     |  0.050 |               0.813 |           0.812 |                0.813 |             0.806 |         0.761 |           0.763 |
| points     |  0.100 |               0.809 |           0.812 |                0.813 |             0.800 |         0.748 |           0.753 |
| points     |  0.200 |               0.800 |           0.805 |                0.804 |             0.788 |         0.718 |           0.731 |
| points     |  0.400 |               0.777 |           0.785 |                0.788 |             0.768 |         0.678 |           0.686 |
| points     |  0.600 |               0.742 |           0.759 |                0.763 |             0.733 |         0.624 |           0.638 |

Each interpolation strategy vs the best SimpleImputer strategy of each dataset (improvement = increase in accuracy):

| scenario   |   rate | imputer            |   n_datasets |   mean_improvement | wins/ties/losses   |   p_value |
|:-----------|-------:|:-------------------|-------------:|-------------------:|:-------------------|----------:|
| ends       |  0.050 | interp-cubic-hold  |           27 |              0.006 | 17/1/9             |     0.110 |
| ends       |  0.050 | interp-linear      |           27 |             -0.016 | 13/0/14            |     0.324 |
| ends       |  0.050 | interp-linear-hold |           27 |              0.006 | 17/1/9             |     0.110 |
| ends       |  0.050 | interp-previous    |           27 |              0.006 | 17/1/9             |     0.110 |
| ends       |  0.100 | interp-cubic-hold  |           27 |              0.006 | 14/0/13            |     0.348 |
| ends       |  0.100 | interp-linear      |           27 |             -0.033 | 10/0/17            |     0.052 |
| ends       |  0.100 | interp-linear-hold |           27 |              0.006 | 14/0/13            |     0.348 |
| ends       |  0.100 | interp-previous    |           27 |              0.006 | 14/0/13            |     0.348 |
| ends       |  0.200 | interp-cubic-hold  |           27 |              0.005 | 16/0/11            |     0.500 |
| ends       |  0.200 | interp-linear      |           27 |             -0.066 | 7/0/20             |     0.001 |
| ends       |  0.200 | interp-linear-hold |           27 |              0.005 | 16/0/11            |     0.500 |
| ends       |  0.200 | interp-previous    |           27 |              0.005 | 16/0/11            |     0.500 |
| ends       |  0.400 | interp-cubic-hold  |           27 |             -0.003 | 12/0/15            |     0.750 |
| ends       |  0.400 | interp-linear      |           27 |             -0.119 | 2/0/25             |     0.000 |
| ends       |  0.400 | interp-linear-hold |           27 |             -0.003 | 12/0/15            |     0.750 |
| ends       |  0.400 | interp-previous    |           27 |             -0.003 | 12/0/15            |     0.750 |
| ends       |  0.600 | interp-cubic-hold  |           27 |             -0.007 | 12/0/15            |     0.530 |
| ends       |  0.600 | interp-linear      |           27 |             -0.113 | 2/0/25             |     0.000 |
| ends       |  0.600 | interp-linear-hold |           27 |             -0.007 | 12/0/15            |     0.530 |
| ends       |  0.600 | interp-previous    |           27 |             -0.007 | 12/0/15            |     0.530 |
| gaps       |  0.050 | interp-cubic-hold  |           27 |              0.020 | 18/0/9             |     0.055 |
| gaps       |  0.050 | interp-linear      |           27 |              0.033 | 19/0/8             |     0.005 |
| gaps       |  0.050 | interp-linear-hold |           27 |              0.033 | 19/0/8             |     0.005 |
| gaps       |  0.050 | interp-previous    |           27 |              0.025 | 19/0/8             |     0.003 |
| gaps       |  0.100 | interp-cubic-hold  |           27 |              0.014 | 16/0/11            |     0.386 |
| gaps       |  0.100 | interp-linear      |           27 |              0.035 | 18/1/8             |     0.016 |
| gaps       |  0.100 | interp-linear-hold |           27 |              0.036 | 19/1/7             |     0.010 |
| gaps       |  0.100 | interp-previous    |           27 |              0.011 | 13/0/14            |     0.336 |
| gaps       |  0.200 | interp-cubic-hold  |           27 |              0.001 | 13/1/13            |     0.764 |
| gaps       |  0.200 | interp-linear      |           27 |              0.038 | 18/0/9             |     0.009 |
| gaps       |  0.200 | interp-linear-hold |           27 |              0.038 | 18/0/9             |     0.006 |
| gaps       |  0.200 | interp-previous    |           27 |              0.004 | 12/0/15            |     0.991 |
| gaps       |  0.400 | interp-cubic-hold  |           27 |             -0.039 | 12/0/15            |     0.178 |
| gaps       |  0.400 | interp-linear      |           27 |              0.025 | 15/0/12            |     0.148 |
| gaps       |  0.400 | interp-linear-hold |           27 |              0.028 | 15/1/11            |     0.086 |
| gaps       |  0.400 | interp-previous    |           27 |             -0.015 | 10/0/17            |     0.170 |
| gaps       |  0.600 | interp-cubic-hold  |           27 |             -0.073 | 8/0/19             |     0.001 |
| gaps       |  0.600 | interp-linear      |           27 |             -0.000 | 13/0/14            |     0.841 |
| gaps       |  0.600 | interp-linear-hold |           27 |              0.007 | 14/1/12            |     0.449 |
| gaps       |  0.600 | interp-previous    |           27 |             -0.026 | 7/1/19             |     0.007 |
| points     |  0.050 | interp-cubic-hold  |           27 |              0.046 | 20/0/7             |     0.000 |
| points     |  0.050 | interp-linear      |           27 |              0.045 | 20/1/6             |     0.000 |
| points     |  0.050 | interp-linear-hold |           27 |              0.045 | 21/0/6             |     0.000 |
| points     |  0.050 | interp-previous    |           27 |              0.039 | 19/0/8             |     0.000 |
| points     |  0.100 | interp-cubic-hold  |           27 |              0.053 | 21/0/6             |     0.000 |
| points     |  0.100 | interp-linear      |           27 |              0.055 | 23/0/4             |     0.000 |
| points     |  0.100 | interp-linear-hold |           27 |              0.057 | 23/1/3             |     0.000 |
| points     |  0.100 | interp-previous    |           27 |              0.044 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-cubic-hold  |           27 |              0.068 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-linear      |           27 |              0.072 | 24/0/3             |     0.000 |
| points     |  0.200 | interp-linear-hold |           27 |              0.071 | 24/0/3             |     0.000 |
| points     |  0.200 | interp-previous    |           27 |              0.056 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-cubic-hold  |           27 |              0.085 | 20/0/7             |     0.000 |
| points     |  0.400 | interp-linear      |           27 |              0.093 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-linear-hold |           27 |              0.095 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-previous    |           27 |              0.076 | 24/0/3             |     0.000 |
| points     |  0.600 | interp-cubic-hold  |           27 |              0.098 | 20/0/7             |     0.002 |
| points     |  0.600 | interp-linear      |           27 |              0.114 | 22/0/5             |     0.000 |
| points     |  0.600 | interp-linear-hold |           27 |              0.119 | 22/0/5             |     0.000 |
| points     |  0.600 | interp-previous    |           27 |              0.088 | 21/0/6             |     0.000 |

### minirocket

Mean accuracy across datasets without missing values: 0.911.

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |  0.050 |               0.906 |           0.905 |                0.906 |             0.906 |         0.905 |           0.906 |
| ends       |  0.100 |               0.900 |           0.888 |                0.900 |             0.900 |         0.895 |           0.898 |
| ends       |  0.200 |               0.875 |           0.842 |                0.875 |             0.875 |         0.874 |           0.872 |
| ends       |  0.400 |               0.814 |           0.727 |                0.814 |             0.814 |         0.812 |           0.812 |
| ends       |  0.600 |               0.716 |           0.602 |                0.716 |             0.716 |         0.707 |           0.712 |
| gaps       |  0.050 |               0.900 |           0.904 |                0.905 |             0.900 |         0.883 |           0.885 |
| gaps       |  0.100 |               0.875 |           0.884 |                0.885 |             0.875 |         0.862 |           0.866 |
| gaps       |  0.200 |               0.817 |           0.841 |                0.842 |             0.828 |         0.811 |           0.815 |
| gaps       |  0.400 |               0.703 |           0.742 |                0.745 |             0.742 |         0.724 |           0.727 |
| gaps       |  0.600 |               0.596 |           0.655 |                0.665 |             0.655 |         0.645 |           0.653 |
| points     |  0.050 |               0.909 |           0.911 |                0.910 |             0.910 |         0.894 |           0.897 |
| points     |  0.100 |               0.907 |           0.910 |                0.909 |             0.907 |         0.877 |           0.880 |
| points     |  0.200 |               0.898 |           0.903 |                0.904 |             0.900 |         0.844 |           0.853 |
| points     |  0.400 |               0.878 |           0.891 |                0.892 |             0.883 |         0.793 |           0.812 |
| points     |  0.600 |               0.847 |           0.865 |                0.866 |             0.849 |         0.736 |           0.752 |

Each interpolation strategy vs the best SimpleImputer strategy of each dataset (improvement = increase in accuracy):

| scenario   |   rate | imputer            |   n_datasets |   mean_improvement | wins/ties/losses   |   p_value |
|:-----------|-------:|:-------------------|-------------:|-------------------:|:-------------------|----------:|
| ends       |  0.050 | interp-cubic-hold  |           27 |             -0.000 | 13/3/11            |     0.962 |
| ends       |  0.050 | interp-linear      |           27 |             -0.001 | 11/4/12            |     0.471 |
| ends       |  0.050 | interp-linear-hold |           27 |             -0.000 | 13/3/11            |     0.962 |
| ends       |  0.050 | interp-previous    |           27 |             -0.000 | 13/3/11            |     0.962 |
| ends       |  0.100 | interp-cubic-hold  |           27 |              0.001 | 15/3/9             |     0.449 |
| ends       |  0.100 | interp-linear      |           27 |             -0.010 | 6/3/18             |     0.011 |
| ends       |  0.100 | interp-linear-hold |           27 |              0.001 | 15/3/9             |     0.449 |
| ends       |  0.100 | interp-previous    |           27 |              0.001 | 15/3/9             |     0.449 |
| ends       |  0.200 | interp-cubic-hold  |           27 |             -0.001 | 12/3/12            |     0.683 |
| ends       |  0.200 | interp-linear      |           27 |             -0.034 | 5/1/21             |     0.000 |
| ends       |  0.200 | interp-linear-hold |           27 |             -0.001 | 12/3/12            |     0.683 |
| ends       |  0.200 | interp-previous    |           27 |             -0.001 | 12/3/12            |     0.683 |
| ends       |  0.400 | interp-cubic-hold  |           27 |             -0.002 | 11/1/15            |     0.692 |
| ends       |  0.400 | interp-linear      |           27 |             -0.089 | 1/0/26             |     0.000 |
| ends       |  0.400 | interp-linear-hold |           27 |             -0.002 | 11/1/15            |     0.692 |
| ends       |  0.400 | interp-previous    |           27 |             -0.002 | 11/1/15            |     0.692 |
| ends       |  0.600 | interp-cubic-hold  |           27 |             -0.003 | 14/0/13            |     0.674 |
| ends       |  0.600 | interp-linear      |           27 |             -0.117 | 1/0/26             |     0.000 |
| ends       |  0.600 | interp-linear-hold |           27 |             -0.003 | 14/0/13            |     0.674 |
| ends       |  0.600 | interp-previous    |           27 |             -0.003 | 14/0/13            |     0.674 |
| gaps       |  0.050 | interp-cubic-hold  |           27 |              0.014 | 17/1/9             |     0.077 |
| gaps       |  0.050 | interp-linear      |           27 |              0.019 | 22/0/5             |     0.001 |
| gaps       |  0.050 | interp-linear-hold |           27 |              0.019 | 22/1/4             |     0.001 |
| gaps       |  0.050 | interp-previous    |           27 |              0.014 | 21/1/5             |     0.003 |
| gaps       |  0.100 | interp-cubic-hold  |           27 |              0.008 | 16/1/10            |     0.435 |
| gaps       |  0.100 | interp-linear      |           27 |              0.017 | 17/1/9             |     0.033 |
| gaps       |  0.100 | interp-linear-hold |           27 |              0.019 | 18/0/9             |     0.020 |
| gaps       |  0.100 | interp-previous    |           27 |              0.009 | 16/2/9             |     0.199 |
| gaps       |  0.200 | interp-cubic-hold  |           27 |             -0.001 | 12/0/15            |     0.866 |
| gaps       |  0.200 | interp-linear      |           27 |              0.023 | 16/0/11            |     0.058 |
| gaps       |  0.200 | interp-linear-hold |           27 |              0.024 | 16/1/10            |     0.032 |
| gaps       |  0.200 | interp-previous    |           27 |              0.010 | 15/0/12            |     0.202 |
| gaps       |  0.400 | interp-cubic-hold  |           27 |             -0.028 | 9/0/18             |     0.155 |
| gaps       |  0.400 | interp-linear      |           27 |              0.010 | 16/0/11            |     0.464 |
| gaps       |  0.400 | interp-linear-hold |           27 |              0.014 | 15/1/11            |     0.296 |
| gaps       |  0.400 | interp-previous    |           27 |              0.011 | 13/0/14            |     0.546 |
| gaps       |  0.600 | interp-cubic-hold  |           27 |             -0.061 | 7/0/20             |     0.002 |
| gaps       |  0.600 | interp-linear      |           27 |             -0.002 | 14/0/13            |     0.934 |
| gaps       |  0.600 | interp-linear-hold |           27 |              0.007 | 15/0/12            |     0.645 |
| gaps       |  0.600 | interp-previous    |           27 |             -0.002 | 11/0/16            |     0.279 |
| points     |  0.050 | interp-cubic-hold  |           27 |              0.012 | 19/2/6             |     0.004 |
| points     |  0.050 | interp-linear      |           27 |              0.013 | 23/1/3             |     0.000 |
| points     |  0.050 | interp-linear-hold |           27 |              0.013 | 24/1/2             |     0.000 |
| points     |  0.050 | interp-previous    |           27 |              0.013 | 22/2/3             |     0.000 |
| points     |  0.100 | interp-cubic-hold  |           27 |              0.024 | 22/1/4             |     0.001 |
| points     |  0.100 | interp-linear      |           27 |              0.027 | 23/1/3             |     0.000 |
| points     |  0.100 | interp-linear-hold |           27 |              0.027 | 23/1/3             |     0.000 |
| points     |  0.100 | interp-previous    |           27 |              0.025 | 22/1/4             |     0.000 |
| points     |  0.200 | interp-cubic-hold  |           27 |              0.042 | 22/0/5             |     0.001 |
| points     |  0.200 | interp-linear      |           27 |              0.048 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-linear-hold |           27 |              0.048 | 23/0/4             |     0.000 |
| points     |  0.200 | interp-previous    |           27 |              0.044 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-cubic-hold  |           27 |              0.064 | 22/0/5             |     0.001 |
| points     |  0.400 | interp-linear      |           27 |              0.077 | 24/0/3             |     0.000 |
| points     |  0.400 | interp-linear-hold |           27 |              0.079 | 24/0/3             |     0.000 |
| points     |  0.400 | interp-previous    |           27 |              0.069 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-cubic-hold  |           27 |              0.091 | 24/0/3             |     0.001 |
| points     |  0.600 | interp-linear      |           27 |              0.109 | 25/0/2             |     0.000 |
| points     |  0.600 | interp-linear-hold |           27 |              0.110 | 25/0/2             |     0.000 |
| points     |  0.600 | interp-previous    |           27 |              0.092 | 24/0/3             |     0.000 |

### tsf

Mean accuracy across datasets without missing values: 0.860.

| scenario   |   rate |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:-----------|-------:|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| ends       |  0.050 |               0.855 |           0.857 |                0.855 |             0.855 |         0.852 |           0.853 |
| ends       |  0.100 |               0.848 |           0.848 |                0.848 |             0.848 |         0.844 |           0.846 |
| ends       |  0.200 |               0.831 |           0.826 |                0.831 |             0.831 |         0.822 |           0.827 |
| ends       |  0.400 |               0.770 |           0.754 |                0.770 |             0.770 |         0.760 |           0.767 |
| ends       |  0.600 |               0.660 |           0.600 |                0.660 |             0.660 |         0.649 |           0.658 |
| gaps       |  0.050 |               0.853 |           0.855 |                0.855 |             0.851 |         0.833 |           0.840 |
| gaps       |  0.100 |               0.835 |           0.841 |                0.842 |             0.831 |         0.812 |           0.819 |
| gaps       |  0.200 |               0.787 |           0.802 |                0.802 |             0.786 |         0.775 |           0.778 |
| gaps       |  0.400 |               0.702 |           0.725 |                0.726 |             0.709 |         0.694 |           0.704 |
| gaps       |  0.600 |               0.622 |           0.649 |                0.652 |             0.639 |         0.633 |           0.640 |
| points     |  0.050 |               0.851 |           0.855 |                0.855 |             0.855 |         0.837 |           0.845 |
| points     |  0.100 |               0.847 |           0.849 |                0.849 |             0.850 |         0.819 |           0.833 |
| points     |  0.200 |               0.841 |           0.846 |                0.845 |             0.840 |         0.800 |           0.820 |
| points     |  0.400 |               0.824 |           0.834 |                0.835 |             0.827 |         0.769 |           0.791 |
| points     |  0.600 |               0.797 |           0.813 |                0.811 |             0.799 |         0.726 |           0.746 |

Each interpolation strategy vs the best SimpleImputer strategy of each dataset (improvement = increase in accuracy):

| scenario   |   rate | imputer            |   n_datasets |   mean_improvement | wins/ties/losses   |   p_value |
|:-----------|-------:|:-------------------|-------------:|-------------------:|:-------------------|----------:|
| ends       |  0.050 | interp-cubic-hold  |           27 |              0.001 | 16/2/9             |     0.090 |
| ends       |  0.050 | interp-linear      |           27 |              0.003 | 16/4/7             |     0.025 |
| ends       |  0.050 | interp-linear-hold |           27 |              0.001 | 16/2/9             |     0.090 |
| ends       |  0.050 | interp-previous    |           27 |              0.001 | 16/2/9             |     0.090 |
| ends       |  0.100 | interp-cubic-hold  |           27 |              0.001 | 14/3/10            |     0.313 |
| ends       |  0.100 | interp-linear      |           27 |              0.001 | 14/2/11            |     0.494 |
| ends       |  0.100 | interp-linear-hold |           27 |              0.001 | 14/3/10            |     0.313 |
| ends       |  0.100 | interp-previous    |           27 |              0.001 | 14/3/10            |     0.313 |
| ends       |  0.200 | interp-cubic-hold  |           27 |              0.003 | 12/2/13            |     0.589 |
| ends       |  0.200 | interp-linear      |           27 |             -0.003 | 12/0/15            |     0.486 |
| ends       |  0.200 | interp-linear-hold |           27 |              0.003 | 12/2/13            |     0.589 |
| ends       |  0.200 | interp-previous    |           27 |              0.003 | 12/2/13            |     0.589 |
| ends       |  0.400 | interp-cubic-hold  |           27 |              0.001 | 13/1/13            |     0.914 |
| ends       |  0.400 | interp-linear      |           27 |             -0.015 | 6/0/21             |     0.014 |
| ends       |  0.400 | interp-linear-hold |           27 |              0.001 | 13/1/13            |     0.914 |
| ends       |  0.400 | interp-previous    |           27 |              0.001 | 13/1/13            |     0.914 |
| ends       |  0.600 | interp-cubic-hold  |           27 |             -0.001 | 11/0/16            |     0.662 |
| ends       |  0.600 | interp-linear      |           27 |             -0.061 | 2/0/25             |     0.000 |
| ends       |  0.600 | interp-linear-hold |           27 |             -0.001 | 11/0/16            |     0.662 |
| ends       |  0.600 | interp-previous    |           27 |             -0.001 | 11/0/16            |     0.662 |
| gaps       |  0.050 | interp-cubic-hold  |           27 |              0.011 | 17/1/9             |     0.015 |
| gaps       |  0.050 | interp-linear      |           27 |              0.013 | 20/1/6             |     0.001 |
| gaps       |  0.050 | interp-linear-hold |           27 |              0.013 | 22/0/5             |     0.000 |
| gaps       |  0.050 | interp-previous    |           27 |              0.009 | 17/1/9             |     0.007 |
| gaps       |  0.100 | interp-cubic-hold  |           27 |              0.015 | 20/0/7             |     0.017 |
| gaps       |  0.100 | interp-linear      |           27 |              0.021 | 24/0/3             |     0.000 |
| gaps       |  0.100 | interp-linear-hold |           27 |              0.021 | 24/0/3             |     0.000 |
| gaps       |  0.100 | interp-previous    |           27 |              0.010 | 17/1/9             |     0.047 |
| gaps       |  0.200 | interp-cubic-hold  |           27 |              0.004 | 13/0/14            |     0.897 |
| gaps       |  0.200 | interp-linear      |           27 |              0.019 | 17/0/10            |     0.010 |
| gaps       |  0.200 | interp-linear-hold |           27 |              0.018 | 18/0/9             |     0.011 |
| gaps       |  0.200 | interp-previous    |           27 |              0.002 | 11/0/16            |     0.915 |
| gaps       |  0.400 | interp-cubic-hold  |           27 |             -0.005 | 12/1/14            |     0.581 |
| gaps       |  0.400 | interp-linear      |           27 |              0.018 | 17/0/10            |     0.106 |
| gaps       |  0.400 | interp-linear-hold |           27 |              0.019 | 17/0/10            |     0.044 |
| gaps       |  0.400 | interp-previous    |           27 |              0.002 | 11/0/16            |     0.611 |
| gaps       |  0.600 | interp-cubic-hold  |           27 |             -0.022 | 7/0/20             |     0.055 |
| gaps       |  0.600 | interp-linear      |           27 |              0.005 | 14/2/11            |     0.572 |
| gaps       |  0.600 | interp-linear-hold |           27 |              0.008 | 14/0/13            |     0.336 |
| gaps       |  0.600 | interp-previous    |           27 |             -0.004 | 9/0/18             |     0.155 |
| points     |  0.050 | interp-cubic-hold  |           27 |              0.004 | 21/1/5             |     0.003 |
| points     |  0.050 | interp-linear      |           27 |              0.008 | 22/1/4             |     0.001 |
| points     |  0.050 | interp-linear-hold |           27 |              0.008 | 22/1/4             |     0.001 |
| points     |  0.050 | interp-previous    |           27 |              0.009 | 20/3/4             |     0.001 |
| points     |  0.100 | interp-cubic-hold  |           27 |              0.012 | 21/0/6             |     0.002 |
| points     |  0.100 | interp-linear      |           27 |              0.014 | 21/2/4             |     0.001 |
| points     |  0.100 | interp-linear-hold |           27 |              0.014 | 21/2/4             |     0.001 |
| points     |  0.100 | interp-previous    |           27 |              0.015 | 21/1/5             |     0.001 |
| points     |  0.200 | interp-cubic-hold  |           27 |              0.020 | 23/0/4             |     0.002 |
| points     |  0.200 | interp-linear      |           27 |              0.024 | 24/1/2             |     0.000 |
| points     |  0.200 | interp-linear-hold |           27 |              0.023 | 24/0/3             |     0.000 |
| points     |  0.200 | interp-previous    |           27 |              0.018 | 22/0/5             |     0.002 |
| points     |  0.400 | interp-cubic-hold  |           27 |              0.028 | 20/0/7             |     0.005 |
| points     |  0.400 | interp-linear      |           27 |              0.038 | 23/0/4             |     0.000 |
| points     |  0.400 | interp-linear-hold |           27 |              0.038 | 24/0/3             |     0.000 |
| points     |  0.400 | interp-previous    |           27 |              0.031 | 23/1/3             |     0.000 |
| points     |  0.600 | interp-cubic-hold  |           27 |              0.045 | 20/1/6             |     0.007 |
| points     |  0.600 | interp-linear      |           27 |              0.060 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-linear-hold |           27 |              0.058 | 23/0/4             |     0.000 |
| points     |  0.600 | interp-previous    |           27 |              0.046 | 22/1/4             |     0.000 |

## Datasets with real missing values

Missing rates: DodgerLoopDay 0.7%, DodgerLoopGame 0.7%, DodgerLoopWeekend 0.7%, MelbournePedestrian 0.3%.

| dataset             | classifier    |   interp-cubic-hold |   interp-linear |   interp-linear-hold |   interp-previous |   simple-mean |   simple-median |
|:--------------------|:--------------|--------------------:|----------------:|---------------------:|------------------:|--------------:|----------------:|
| DodgerLoopDay       | 1nn-euclidean |               0.490 |           0.517 |                0.514 |             0.502 |         0.508 |           0.519 |
| DodgerLoopDay       | catch22       |               0.536 |           0.516 |                0.527 |             0.530 |         0.522 |           0.526 |
| DodgerLoopDay       | minirocket    |               0.604 |           0.594 |                0.596 |             0.603 |         0.603 |           0.600 |
| DodgerLoopDay       | tsf           |               0.652 |           0.657 |                0.656 |             0.660 |         0.657 |           0.659 |
| DodgerLoopGame      | 1nn-euclidean |               0.807 |           0.804 |                0.804 |             0.814 |         0.812 |           0.813 |
| DodgerLoopGame      | catch22       |               0.693 |           0.695 |                0.697 |             0.701 |         0.693 |           0.700 |
| DodgerLoopGame      | minirocket    |               0.852 |           0.863 |                0.862 |             0.866 |         0.874 |           0.870 |
| DodgerLoopGame      | tsf           |               0.841 |           0.841 |                0.841 |             0.844 |         0.836 |           0.836 |
| DodgerLoopWeekend   | 1nn-euclidean |               0.986 |           0.986 |                0.986 |             0.986 |         0.985 |           0.985 |
| DodgerLoopWeekend   | catch22       |               0.970 |           0.970 |                0.972 |             0.972 |         0.970 |           0.970 |
| DodgerLoopWeekend   | minirocket    |               0.980 |           0.975 |                0.980 |             0.980 |         0.975 |           0.975 |
| DodgerLoopWeekend   | tsf           |               0.983 |           0.983 |                0.983 |             0.983 |         0.981 |           0.981 |
| MelbournePedestrian | 1nn-euclidean |               0.942 |           0.942 |                0.942 |             0.942 |         0.941 |           0.941 |
| MelbournePedestrian | catch22       |               0.926 |           0.925 |                0.925 |             0.926 |         0.924 |           0.924 |
| MelbournePedestrian | minirocket    |               0.960 |           0.959 |                0.959 |             0.960 |         0.957 |           0.957 |
| MelbournePedestrian | tsf           |               0.958 |           0.958 |                0.958 |             0.958 |         0.956 |           0.955 |
