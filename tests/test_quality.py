import numpy as np
import pandas as pd
from test_universe import DAYS, _panel

from vnalpha.data.quality import quality_report


def test_quality_report_survives_failing_sources(tmp_path):
    p = _panel()
    c = p.close.copy()
    c.loc[DAYS[10], "A"] = np.nan  # missing bar between tradable days
    c.loc[DAYS[20] :, "B"] = 10.0
    c.loc[DAYS[30], "C"] = 20.0  # +100% vs band 0.07
    p = Panel_replace(p, c)

    def vci(s):
        if s == "B":
            raise IndexError("empty payload")
        return pd.DataFrame({"close": p.close[s]})

    def yahoo(s):
        raise KeyError("timestamp")

    r = quality_report(p, ["A", "B", "C"], tmp_path / "q.md", manifest=None, vci=vci, yahoo=yahoo)
    assert r["skipped"] == {"ssi": 1, "yahoo": 3}
    assert r["n_missing_bars"] == 1 and r["n_stall_runs"] >= 1 and r["n_band_breach"] >= 1
    txt = (tmp_path / "q.md").read_text()
    for h in ("(a)", "(b)", "(c)", "(d)"):
        assert h in txt


def Panel_replace(p, close):
    from dataclasses import replace

    return replace(p, close=close, tradable=close.notna(), open=close, high=close, low=close)
