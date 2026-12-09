"""Repository-level pytest configuration (applies to ``pytest --doctest-modules src``).

numpy 2 prints scalars as ``np.float64(0.5)``; the docstring examples were written for plain ``0.5``.
"""

import numpy as np
import pytest


@pytest.fixture(autouse=True)
def _plain_numpy_scalars_in_doctests():
    old = np.get_printoptions()["legacy"]
    np.set_printoptions(legacy="1.25")
    yield
    np.set_printoptions(legacy=old)
