"""Check that aeon's InterpolationImputer gives the same values as pyts."""

import numpy as np
import pytest
from aeon.testing.data_generation import make_example_3d_numpy
from aeon.transformations.collection import InterpolationImputer
from pyts.preprocessing import InterpolationImputer as PytsInterpolationImputer

STRATEGIES = [
    "linear",
    "slinear",
    "quadratic",
    "cubic",
    "zero",
    "previous",
    "next",
    "nearest",
    2,
]


@pytest.mark.parametrize("strategy", STRATEGIES)
@pytest.mark.parametrize("rate", [0.1, 0.3, 0.6])
def test_matches_pyts(strategy, rate):
    """Same imputed values, including extrapolation at both ends."""
    X, _ = make_example_3d_numpy(
        n_cases=20, n_channels=1, n_timepoints=60, random_state=0
    )
    rng = np.random.RandomState(0)
    X[rng.rand(*X.shape) < rate] = np.nan
    # Keep enough observed values in each series for every strategy.
    X[:, :, 10:14] = 1.0
    expected = PytsInterpolationImputer(strategy=strategy).transform(X[:, 0])
    # pyts always extrapolates.
    imputer = InterpolationImputer(strategy=strategy, extrapolate=True)
    Xt = imputer.fit_transform(X)
    np.testing.assert_allclose(Xt[:, 0], expected, rtol=1e-9, atol=1e-9)
