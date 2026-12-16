import pytest

from vnalpha.config import load_config
from vnalpha.synthetic import make_synthetic_panel


@pytest.fixture(scope="session")
def synthetic_panel():
    return make_synthetic_panel(n_days=600, n_symbols=60, ic=0.05, seed=0)[0]


@pytest.fixture(scope="session")
def cut_dates(synthetic_panel):
    idx = synthetic_panel.index
    return [idx[int(len(idx) * q)] for q in (0.40, 0.70, 0.95)]


@pytest.fixture(scope="session")
def cfg():
    return load_config()
