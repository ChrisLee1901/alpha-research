from collections.abc import Callable, Sequence

import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel


def assert_no_lookahead(
    fn: Callable[[Panel], pd.DataFrame],
    panel: Panel,
    cut_dates: Sequence[pd.Timestamp],
    atol: float = 1e-10,
) -> None:
    """fn on data truncated at d must equal fn on full data restricted to <= d."""
    name = getattr(fn, "__name__", repr(fn))
    full = fn(panel)
    for d in cut_dates:
        cut = fn(panel.slice(None, d))
        ref = full.loc[:d]
        if not (cut.index.equals(ref.index) and cut.columns.equals(ref.columns)):
            raise AssertionError(f"lookahead in {name} at {d.date()}: shape/index mismatch")
        a, b = cut.to_numpy(float), ref.to_numpy(float)
        bad = int((~(np.isclose(a, b, atol=atol, rtol=0) | (np.isnan(a) & np.isnan(b)))).sum())
        if bad:
            raise AssertionError(f"lookahead in {name} at {d.date()}: {bad} mismatching cells")
