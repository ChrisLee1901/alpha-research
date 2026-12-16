"""Share-based long-only daily backtester: lots, costs, cash, delist exit. Fills at close t+1."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel


@dataclass(frozen=True)
class Costs:
    fee: float = 0.0015
    sell_tax: float = 0.001
    slippage: float = 0.0005

    def scale(self, k: float) -> "Costs":
        return Costs(self.fee * k, self.sell_tax * k, self.slippage * k)


@dataclass(frozen=True)
class BTConfig:
    init_nav: float = 1e9
    lot: int = 100
    adv_cap: float = 0.10
    adv_window: int = 20
    lock_tol: float = 0.003
    settle_days: int = 2
    costs: Costs = Costs()
    delist_haircut: float = 0.0
    frictionless: bool = False  # True: fractional shares, zero costs, no locks/T+2/ADV


@dataclass
class BTResult:
    nav: pd.Series
    positions: pd.DataFrame
    trades: pd.DataFrame
    turnover: pd.Series
    blocked: pd.DataFrame  # date, symbol, reason; Task 4.2 adds locks/T+2/ADV reasons


def run_backtest(target: pd.DataFrame, p: Panel, cfg: BTConfig, start=None, end=None) -> BTResult:
    if not set(target.columns) <= set(p.close.columns):
        raise ValueError("target has symbols missing from the panel")
    t = target.fillna(0.0)
    if (t.values < 0).any() or (t.sum(axis=1) > 1 + 1e-9).any():
        raise ValueError("target rows must be >= 0 and sum to <= 1")
    t = t.reindex(columns=p.close.columns, fill_value=0.0)

    days = p.index[(p.index >= (start or p.index[0])) & (p.index <= (end or p.index[-1]))]
    close, ff = p.close.loc[days].to_numpy(), p.close_ff.loc[days].fillna(0.0).to_numpy()
    ex = p.index.searchsorted(t.index, side="right")  # exec session = next after signal day
    tgt = {p.index[i]: t.iloc[k].to_numpy() for k, i in enumerate(ex) if i < len(p.index)}
    last_bar = p.close.apply(pd.Series.last_valid_index)
    gap = len(p.index) - 1 - p.index.get_indexer(last_bar)  # sessions without a bar to panel end
    # shortcut: delisted = no bar for >= 20 sessions to panel end, so a stock delisted in the final
    # 20 sessions is only valued at its ffilled close; use the symbol's listing status when available
    delist_day = last_bar.where((gap >= 20) & (last_bar < p.index[-1])).to_numpy()

    fr = cfg.frictionless
    c = cfg.costs.scale(0) if fr else cfg.costs
    buy_f, sell_f = 1 + c.fee + c.slippage, 1 - c.fee - c.slippage - c.sell_tax
    sh, cash = np.zeros(close.shape[1]), cfg.init_nav
    syms, rows, blocked = p.close.columns, [], []
    nav, pos, turn = [], [], {}

    def trade(d, j, q, px, side):
        nonlocal cash
        val = q * px
        cost = abs(val) * (buy_f - 1 if q > 0 else 1 - sell_f)
        cash -= val + cost if q > 0 else -(abs(val) - cost)
        sh[j] += q
        rows.append((d, syms[j], side, abs(q), px, cost))
        return abs(val)

    for i, d in enumerate(days):
        px, traded = close[i], 0.0
        for j in np.flatnonzero((sh > 0) & (delist_day == d.to_datetime64())):
            traded += trade(d, j, -sh[j], px[j] * (1 + cfg.delist_haircut), "delist_exit")
        if d in tgt:
            nav_pre = cash + (sh * ff[i]).sum()
            ok = ~np.isnan(px) & ~(delist_day <= d.to_datetime64())
            blocked += [(d, s, "untradable") for s in syms[~ok & ((tgt[d] > 0) | (sh > 0))]]
            raw = np.where(ok, tgt[d] * nav_pre / np.where(ok, px, 1.0), 0.0)
            want = raw if fr else np.floor(raw / cfg.lot) * cfg.lot
            want = np.where(ok, want, sh)  # cannot trade without a price: keep holding
            for j in np.flatnonzero(want < sh):
                traded += trade(d, j, want[j] - sh[j], px[j], "sell")
            buy = np.where(want > sh, want - sh, 0.0)
            need = (buy * np.where(ok, px, 0.0)).sum() * buy_f
            if need > cash:
                buy *= max(cash, 0.0) / need
                buy = buy if fr else np.floor(buy / cfg.lot) * cfg.lot
            for j in np.flatnonzero(buy > 0):
                traded += trade(d, j, buy[j], px[j], "buy")
            turn[d] = traded / nav_pre
        nav.append(cash + (sh * ff[i]).sum())
        pos.append(sh.copy())

    return BTResult(
        nav=pd.Series(nav, index=days),
        positions=pd.DataFrame(pos, index=days, columns=syms),
        trades=pd.DataFrame(rows, columns=["date", "symbol", "side", "shares", "price", "cost"]),
        turnover=pd.Series(turn, dtype=float),
        blocked=pd.DataFrame(blocked, columns=["date", "symbol", "reason"]),
    )
