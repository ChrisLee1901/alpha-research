"""Long (date, symbol) feature table and rank label for the ML layer."""

import numpy as np
import pandas as pd

from vnalpha.factors.library import compute_factor
from vnalpha.factors.ops import cs_rank
from vnalpha.research.evaluate import trials
from vnalpha.research.labels import split_labels
from vnalpha.research.splits import split_range


def make_dataset(p, universe, cfg, dates, kk, split="dev") -> tuple[pd.DataFrame, pd.Series]:
    """X: 8 columns = cs_rank of the neutralised, direction-signed factors (two-sided factor: the
    side with positive t_train in kk, as composite_all); NaN -> 0.5. y: cs_rank of the split's labels
    (purged at the split end). Only universe members on `dates`; rows with NaN y dropped."""
    end = split_range(cfg, split)[1]
    p, universe = p.slice(None, end), universe.loc[:end]
    t_train = dict(zip(kk.trial, kk.t_train, strict=True))
    cols = universe.columns
    dates = pd.DatetimeIndex(dates)
    dates = dates[(dates <= end) & dates.isin(p.index)]
    mask = universe.reindex(index=dates, columns=cols, fill_value=False).to_numpy(bool)
    i, j = np.nonzero(mask)
    idx = pd.MultiIndex.from_arrays([dates[i], cols[j]], names=["date", "symbol"])

    def long(df):
        return pd.Series(df.reindex(index=dates, columns=cols).to_numpy()[i, j], index=idx)

    feats = {}
    for t, f, d in trials(cfg):
        if t[-1] in "+-" and t not in t_train:
            raise KeyError(f"{t} missing from kk")
        if t[-1] in "+-" and not t_train[t] > 0:
            continue
        feats[f] = long(cs_rank(compute_factor(f, p, cfg, universe) * d))
    X = pd.DataFrame(feats).fillna(0.5)
    lab = split_labels(p, cfg, split, h=cfg.ml["label_h"]).where(universe)
    y = long(cs_rank(lab))
    ok = y.notna()
    return X[ok], y[ok]
