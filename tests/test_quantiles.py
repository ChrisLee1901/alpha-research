import pandas as pd

from vnalpha.research.labels import forward_returns, rebalance_dates
from vnalpha.research.quantiles import monotonicity, quantile_returns, top_turnover
from vnalpha.synthetic import make_synthetic_panel


def test_quantiles_monotone_on_planted():
    p, s = make_synthetic_panel(ic=0.05, seed=0)
    uni = pd.DataFrame(True, index=p.close.index, columns=p.close.columns)
    d = rebalance_dates(p.close.index)
    qr = quantile_returns(s, forward_returns(p.close, 1), uni, d)
    assert list(qr.columns) == [1, 2, 3, 4, 5]
    assert monotonicity(qr) > 0.8
    assert qr[5].mean() > qr[1].mean()


def test_turnover_constant_factor_zero():
    _p, s = make_synthetic_panel(n_days=100, n_symbols=50, seed=0)
    const = pd.DataFrame([s.iloc[0].values] * len(s), index=s.index, columns=s.columns)
    uni = pd.DataFrame(True, index=s.index, columns=s.columns)
    t = top_turnover(const, uni, rebalance_dates(s.index))
    assert len(t) > 0 and (t == 0).all()
