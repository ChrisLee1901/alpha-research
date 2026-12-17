# Python tooling (Dec 2026) and 2-3 day project archetypes for a Quant Research Intern portfolio repo

Research date: 2026-12-16. Version and date data below were pulled live from the PyPI JSON API (`https://pypi.org/pypi/<pkg>/json`) and the GitHub REST API on 2026-12-16 unless noted. "Classifiers" means the Python versions the package itself declares on PyPI.

## Q1. Tooling status in late 2026: what is safe, what is risky, and should you write your own backtester?

### Takeaway
The core scientific stack has moved to numpy 2.5 / pandas 3.1 / Python >= 3.12, and most quant libraries kept up: the Stefan Jansen "-reloaded" family, vectorbt (open source), bt, skfolio, Riskfolio-Lib, arch, statsmodels, LightGBM, XGBoost, SHAP and Optuna all had 2026 releases. The risky ones are backtrader (no release since April 2023), mlfinlab (proprietary, not on PyPI), pandas-ta (GitHub repo gone), `ta` (stale), mlfinpy (pins numpy<1.27), Qlib (PyPI wheel lags, official dataset disabled), and zipline-reloaded (pins pandas<3, which clashes with vectorbt). For a 2-3 day project, a transparent home-made vectorized weights backtester (~150-250 lines), cross-checked against one library at zero cost, is the best fit.

### Cited Findings

**Core stack (all verified on PyPI, 2026-12-16)**
- numpy 2.5.5 (2026-11-15) requires Python >= 3.12; 2.6.0rc1 is out (2026-12-08) — [PyPI numpy](https://pypi.org/project/numpy/)
- pandas 3.1.2 (2026-11-30) requires Python >= 3.11 and numpy >= 2.0.2 — [PyPI pandas](https://pypi.org/project/pandas/)
- scipy 1.18.1 (2026-08-21) requires Python >= 3.12 — [PyPI scipy](https://pypi.org/project/scipy/)
- scikit-learn 1.10.0 (2026-12-09) requires Python >= 3.12 — [PyPI scikit-learn](https://pypi.org/project/scikit-learn/)
- statsmodels 0.15.0 (2026-08-27), numpy<3, classifiers 3.10-3.14 (first minor release since 0.14.x) — [PyPI statsmodels](https://pypi.org/project/statsmodels/)
- arch 9.0.0 (2026-11-11), classifiers 3.10-3.15 (GARCH, unit-root/cointegration tests, bootstrap) — [PyPI arch](https://pypi.org/project/arch/)
- lightgbm 4.7.0 (2026-07-18), classifiers 3.10-3.14 — [PyPI lightgbm](https://pypi.org/project/lightgbm/)
- xgboost 3.4.1 (2026-08-15) requires Python >= 3.12 — [PyPI xgboost](https://pypi.org/project/xgboost/)
- shap 0.54.1 (2026-10-16) requires Python >= 3.12 and numpy >= 2 — [PyPI shap](https://pypi.org/project/shap/)
- optuna 5.1.0 (2026-11-16); 5.0.0 was a major release on 2026-09-07 — [PyPI optuna](https://pypi.org/project/optuna/)
- polars 2.2.0 (2026-11-24); 2.0.0 was a major release on 2026-10-06, and the package is now split into `polars-runtime-*` wheels — [PyPI polars](https://pypi.org/project/polars/)
- duckdb 2.0.1 (2026-11-20) requires Python >= 3.11 — [PyPI duckdb](https://pypi.org/project/duckdb/)
- pyarrow 26.0.1 (2026-11-03) — [PyPI pyarrow](https://pypi.org/project/pyarrow/)
- numba 0.68.1 (2026-10-27) pins numpy<2.6, so it will block numpy 2.6 once that is final — [PyPI numba](https://pypi.org/project/numba/)
- uv 0.13.16 (released 2026-12-16; weekly cadence) — [PyPI uv](https://pypi.org/project/uv/)
- pytest 9.2.0 (2026-10-27); hypothesis 6.177.0 (2026-12-16, has numpy/pandas extras for property tests) — [PyPI pytest](https://pypi.org/project/pytest/), [PyPI hypothesis](https://pypi.org/project/hypothesis/)
- Reporting: streamlit 1.68.0 (2026-12-01), marimo 0.26.1 (2026-12-03), quarto-cli 1.11.9 (2026-11-02), matplotlib 3.11.2, plotly 7.2.0 — [PyPI streamlit](https://pypi.org/project/streamlit/), [PyPI marimo](https://pypi.org/project/marimo/), [PyPI quarto-cli](https://pypi.org/project/quarto-cli/), [PyPI matplotlib](https://pypi.org/project/matplotlib/), [PyPI plotly](https://pypi.org/project/plotly/)

**Quant analytics: Quantopian lineage ("-reloaded", maintained by Stefan Jansen)**
- alphalens-reloaded 0.5.1 (2026-10-26), Python 3.11-3.15, pandas >= 1.5 and < 4.0 (pandas 3 OK). GitHub pushed 2026-12-15, 715 stars, 0 open issues — [PyPI](https://pypi.org/project/alphalens-reloaded/), [GitHub](https://github.com/stefan-jansen/alphalens-reloaded)
- pyfolio-reloaded 0.10.3 (2026-12-02), Python 3.11-3.15, pandas < 3.2 — [PyPI](https://pypi.org/project/pyfolio-reloaded/)
- empyrical-reloaded 0.7.3 (2026-11-16), Python >= 3.11 — [PyPI](https://pypi.org/project/empyrical-reloaded/)
- zipline-reloaded 3.2.1 (2026-10-25), Python 3.11-3.14, **pandas < 3.0** on every Python version. GitHub pushed 2026-12-14, 2,045 stars — [PyPI](https://pypi.org/project/zipline-reloaded/), [GitHub](https://github.com/stefan-jansen/zipline-reloaded)
- quantstats 0.0.86 (2026-09-27), classifiers 3.10-3.13, pandas >= 2.0; GitHub pushed 2026-11-02, 8,029 stars, 59 open issues — [PyPI](https://pypi.org/project/quantstats/), [GitHub](https://github.com/ranaroussi/quantstats)

**Backtesters**
- vectorbt (open source) 1.2.2 (2026-11-28), Python 3.11-3.14, **requires numpy >= 2.4.6 and pandas >= 3.0.3, < 4.0**; GitHub pushed 2026-11-28, 10,178 stars — [PyPI](https://pypi.org/project/vectorbt/), [GitHub](https://github.com/polakowo/vectorbt)
- vectorbt's README calls it the community edition of VectorBT PRO, under Apache 2.0 with Commons Clause (free to use, but not to sell). One docs index claims AGPL-3.0, which conflicts; treat the LICENSE file as authoritative — [vectorbt README](https://raw.githubusercontent.com/polakowo/vectorbt/master/README.md); conflicting claim at [docsearch](https://docsearch.algolia.com/mcp/docs/repo/polakowo/vectorbt)
- VectorBT PRO is paid and proprietary (current v2026.10.5). Licensees may not "vend, publish, distribute" the source, and stopping the subscription stops updates. It is not usable in a public free repo — [vectorbt.pro FAQ](https://vectorbt.pro/faq), [vectorbt.pro terms](https://vectorbt.pro/terms/remarks)
- backtrader: last PyPI release 1.9.78.123 on 2023-04-19, classifiers only Python 3.2-3.7; GitHub last push 2024-08-19 (GPL-3.0). A community fork, `backtrader2`, exists, but I found no evidence of numpy 2 testing — [PyPI backtrader](https://pypi.org/project/backtrader/), [GitHub](https://github.com/mementum/backtrader), [PyPI backtrader2](https://pypi.org/project/backtrader2/)
- bt 1.4.1 (2026-10-10), MIT, GitHub pushed 2026-12-15, 3,057 stars (several releases in Sep-Oct 2026) — [PyPI bt](https://pypi.org/project/bt/), [GitHub](https://github.com/pmorissette/bt)
- backtesting.py 0.6.6 (2026-07-22), AGPL-3.0, single-asset and event-style — [PyPI backtesting](https://pypi.org/project/backtesting/)
- nautilus_trader 1.231.0 stable (2026-08-02), with 2.0.0rc11 on 2026-12-14, LGPL-3.0. It is a production event-driven engine and too heavy for 2-3 days — [PyPI nautilus_trader](https://pypi.org/project/nautilus_trader/)

**Qlib (Microsoft)**
- PyPI `pyqlib` latest is 0.9.7 (2025-08-15), with classifiers only up to Python 3.12. The GitHub releases page shows a newer v0.9.8 tag ("08 Oct", year not displayed) that adds security hardening (`trusted=True` needed to load recorder artifacts). It is not on PyPI — [PyPI pyqlib](https://pypi.org/project/pyqlib/), [GitHub releases](https://github.com/microsoft/qlib/releases)
- The Qlib README support table lists Python 3.8-3.12 only. It says "The official dataset is disabled temporarily" and points to the community `chenditc/investment_data` release instead. Its pyproject still has a `numpy<2.0.0` pin, in the optional RL/torch-on-macOS group — [GitHub qlib](https://github.com/microsoft/qlib), [qlib pyproject.toml](https://raw.githubusercontent.com/microsoft/qlib/main/pyproject.toml)
- The repo is very active: 51,106 stars, pushed 2026-12-09. It is now paired with RD-Agent (15,773 stars, pushed 2026-12-10), an "LLM-driven Auto Quant Factory" for automated factor mining (paper arXiv 2505.15155) — [GitHub qlib](https://github.com/microsoft/qlib), [GitHub RD-Agent](https://github.com/microsoft/RD-Agent)
- In the README's example `qrun` output for LightGBM + Alpha158 (market not stated), excess return without cost is 17.8% annualized with IR 2.00 and max drawdown -8.2%; with cost it is 12.9% with IR 1.44 — [GitHub qlib](https://github.com/microsoft/qlib)

**Portfolio construction**
- skfolio 1.17.8 (2026-12-16; four releases in two days), BSD-3, Python 3.10-3.14, GitHub pushed 2026-12-16. It ships `WalkForward` and `CombinatorialPurgedCV` cross-validators, plus MeanRisk, HRP, HERC, RiskBudgeting, BlackLitterman and factor-model priors in the sklearn API — [PyPI skfolio](https://pypi.org/project/skfolio/), [skfolio API](https://skfolio.org/api.html)
- Riskfolio-Lib 7.4.1 (2026-11-04), BSD-3, Python 3.10-3.14 — [PyPI](https://pypi.org/project/Riskfolio-Lib/)
- PyPortfolioOpt 1.6.0 (2026-02-26), the first release since 1.5.6 (2024-12-01), numpy < 3 — [PyPI](https://pypi.org/project/PyPortfolioOpt/)

**Technical indicators / feature libraries**
- pandas-ta: the last PyPI release is 0.4.71b0 (2025-09-14), with a single classifier (Python 3.12). The GitHub repo `twopirllc/pandas-ta` returns HTTP 404 (2026-12-16), though the package is still installable from PyPI — [PyPI pandas-ta](https://pypi.org/project/pandas-ta/); 404 observed at [github.com/twopirllc/pandas-ta](https://github.com/twopirllc/pandas-ta)
- The pandas-ta-openbb PyPI page warned the library "will be archived" unless support arrived by July 1, 2026 — [PyPI pandas-ta-openbb](https://pypi.org/project/pandas-ta-openbb/)
- pandas-ta-classic 0.9.0 (2026-10-28), Python 3.11-3.15, numpy >= 2. It is the fork vectorbt's `[full]` extra now depends on — [PyPI pandas-ta-classic](https://pypi.org/project/pandas-ta-classic/), [PyPI vectorbt deps](https://pypi.org/project/vectorbt/)
- TA-Lib 0.8.4 (2026-12-05), classifiers 3.9-3.15 — [PyPI TA-Lib](https://pypi.org/project/TA-Lib/)
- `ta` 0.11.0 (2023-11-02), classifiers 3.6-3.7, stale — [PyPI ta](https://pypi.org/project/ta/)
- gplearn 0.4.3 (2026-01-07; the first release since 2022), symbolic regression usable for formulaic-alpha search — [PyPI gplearn](https://pypi.org/project/gplearn/)

**López de Prado-style tooling**
- mlfinlab is not on PyPI (JSON API 404). Its GitHub repo was last pushed 2023-10-02 and has a NOASSERTION (proprietary) license — [GitHub hudson-and-thames/mlfinlab](https://github.com/hudson-and-thames/mlfinlab)
- RiskLabAI 3.2.0 (2026-10-02), Python 3.12-3.14, numpy >= 2.2 — [PyPI RiskLabAI](https://pypi.org/project/RiskLabAI/)
- mlfinpy 0.1.2 (2024-10-09) pins `numpy<1.27`, so it is broken on a numpy 2 stack — [PyPI mlfinpy](https://pypi.org/project/mlfinpy/)

**C++ bindings**
- pybind11 3.1.0 (2026-08-06), classifiers 3.9-3.15; nanobind 3.1.0 (2026-09-18); scikit-build-core 1.2.0 (2026-12-11) — [PyPI pybind11](https://pypi.org/project/pybind11/), [PyPI nanobind](https://pypi.org/project/nanobind/), [PyPI scikit-build-core](https://pypi.org/project/scikit-build-core/)

**Data access libraries (relevant to archetype feasibility)**
- vnstock: the PyPI simple index returns 404 for `vnstock` (2026-12-16). The vendor's onboarding doc says "Generation 6 (`vnstock` 6.0.4 with `vnstock-oapi` 0.1.5) is the only line that runs." It installs only via `--extra-index-url https://vnstocks.com/api/packages` with exact pins, needs a vnstocks.com account key (free Community tier exists), and "has **no default source** and reads data with the user's own Open API key at a source the user chose" — [vnstocks.com vibe-onboarding.md](https://vnstocks.com/files/vibe-onboarding.md), [vnstocks.com/onboard](https://vnstocks.com/onboard)
- The vnstock GitHub repo is now marked historical. It says versions older than generation 6 "stop working on 10 November 2026" and grants no source-code rights — [GitHub thinh-vu/vnstock](https://github.com/thinh-vu/vnstock)
- Older third-party docs cite 20 requests/min for guests and 60/min for the free Community key. That may be outdated for gen 6 — [context7 vnstock](https://context7.com/thinh-vu/vnstock)
- yfinance 1.8.0 (2026-11-03) — [PyPI yfinance](https://pypi.org/project/yfinance/)
- Direct Yahoo chart-API test (2026-12-16): `FPT.VN` and `VCB.VN` return 2,839 daily bars from 2015-01-01 to 2025-12-15 with `adjclose`. `FPT.VN` has 167 zero-volume rows, likely holidays. `E1VFVN30.VN` (the VN30 ETF) has daily bars from 2015-01-05 but only 1,788 nonzero-volume days. `^VNINDEX.VN` returns no daily history — direct query of `https://query1.finance.yahoo.com/v8/finance/chart/<symbol>`, verified by this researcher
- vnquant 0.1.23 (2025-10-03), classifiers to 3.12 — [PyPI vnquant](https://pypi.org/project/vnquant/)
- ccxt 4.5.97 (2026-12-09) — [PyPI ccxt](https://pypi.org/project/ccxt/)
- Binance public bulk data (`data.binance.vision`, USD-M futures) has monthly folders for aggTrades, bookTicker, fundingRate, indexPriceKlines, klines, markPriceKlines and premiumIndexKlines, plus daily `bookDepth` and `metrics`. `BTCUSDT` fundingRate monthly files start in 2020-01, and every zip has a `.CHECKSUM` — direct S3 listing of [data.binance.vision](https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/); checksum note in [binance-public-data README](https://github.com/binance/binance-public-data)
- exchange-calendars 4.13.4 and pandas-market-calendars 5.7.2 are both active (2026-11/12) — [PyPI exchange-calendars](https://pypi.org/project/exchange-calendars/), [PyPI pandas-market-calendars](https://pypi.org/project/pandas-market-calendars/)

**Own backtester vs library**
- Reddit r/algotrading threads (2024-2025) split. Some write their own because retail-scale backtests are simple and writing one teaches you how fills and costs should work. Others warn you will "reinvent the wheel" less efficiently and with more errors. This is anecdotal — [r/algotrading Jan 2025 via redlib mirror](https://axebps-redlib.hf.space/r/algotrading/comments/1i6ftim/library_do_you_guys_use_for_backtesting), [r/algotrading Sep 2024 mirror](https://redlib.hbubli.cc/r/algotrading/comments/1fi83nx/python_librarybacktesting)
- Vectorized backtesters parallelize better and are usually faster than event-driven ones — [QuantRocket blog](https://www.quantrocket.com/blog/backtest-speed-comparison/)
- The vectorized approach "clearly has limits" for complex execution logic, but many simple strategies can be backtested vectorized — [O'Reilly, Python for Algorithmic Trading ch. 4](https://oreilly.com/library/view/python-for-algorithmic/9781492053347/ch04.html)
- Yin et al. (arXiv 2603.20319, March 2026) ran 15 strategies through five open-source engines. They found 0.000% divergence at zero transaction cost, with divergence coming entirely from cost implementation (up to 3.71% for high-turnover rotation). Source-code review found 7 undocumented defects across 3 engines. Signs of metrics never flipped — [arXiv 2603.20319](https://arxiv.org/abs/2603.20319)

### Inferences
- **Recommended Python: 3.13** (or 3.12), managed with `uv` and a committed `uv.lock`. numpy 2.5, scipy 1.18, scikit-learn 1.10, xgboost 3.4 and shap 0.54 all need >= 3.12. quantstats and backtrader-era tools top out at 3.13 classifiers, and Qlib at 3.12. Avoid 3.14/3.15 for a 2-3 day sprint, since some wheels (quantstats, lightgbm classifiers) do not declare them yet.
- **Recommended minimal stack (low risk):** numpy, pandas 3.x (or polars 2.x for ETL), pyarrow/parquet, duckdb, scipy, statsmodels, arch, scikit-learn, lightgbm, shap, optuna (optional), alphalens-reloaded (IC/quantile tear sheet as an industry-standard cross-check), quantstats or empyrical-reloaded (performance stats), matplotlib/plotly, pytest + hypothesis, and uv.
- **Do not combine** zipline-reloaded (pandas<3) with vectorbt 1.2.x (pandas>=3.0.3); they cannot share one environment. Zipline also needs data bundle ingestion, which is days of work for non-US data, so skip it.
- **Avoid:** backtrader (stale since 2023, classifiers 3.7), mlfinlab (proprietary), mlfinpy (numpy<1.27), `ta` (stale), VectorBT PRO (paid, cannot publish), Qlib as the main engine (PyPI lags, Python <= 3.12, dataset disabled, steep learning curve; 1-2 days just to set up a custom market). pandas-ta is usable but orphaned; prefer TA-Lib or pandas-ta-classic, or simply hand-write the 10-20 operators needed (rank, ts_mean, ts_std, ts_corr, delta, decay_linear), which is more transparent anyway.
- **Own backtester: yes, for this project.** For daily cross-sectional or time-series strategies, a weights-based vectorized engine (target weights at close t, shifted to trade at t+1, PnL = w_{t-1} · r_t - cost · |Δw|) fits in ~150-250 lines and is easy for a reviewer to audit. The Yin et al. finding suggests a cheap credibility test: reproduce the zero-cost equity curve with vectorbt or bt (bit-for-bit agreement expected), then document how costs are modeled. That shows transparency and library literacy without inheriting a black box.
- **C++ component:** nanobind + scikit-build-core (or pybind11) is current and maintained. On Windows it needs MSVC Build Tools, the main time risk. numba 0.68 is a lower-risk alternative for speed, but it does not tick the JD's "C++" box.
- **pandas 3 caveat (from prior knowledge, not re-verified this session):** pandas 3.0 made Copy-on-Write the default and introduced a default string dtype. Older code copied from blogs or ML4T 2nd edition may warn or break, so pin pandas in `uv.lock`.

### Gaps
- No direct verification that backtrader or backtrader2 actually fail under numpy 2.x; the evidence is staleness only.
- Could not confirm whether Qlib v0.9.8 is from Oct 2025 or Oct 2026 (the releases page hides the year), or whether a numpy-2-compatible wheel exists for Python 3.13.
- vectorbt free vs PRO feature-by-feature comparison was not retrieved.
- vnstock gen-6: which Vietnamese "sources" (broker Open APIs) offer free keys, their history depth (daily, intraday, VN30F derivatives) and rate limits were not verified. The onboarding doc deliberately names no source.
- Yahoo VN data quality (adjustment correctness for splits/stock dividends, which are common in Vietnam) was not audited; only coverage was checked.
- Whether Binance public data keeps delisted perpetual symbols (needed to avoid survivorship bias) was not verified.

## Q2. Which project archetypes fit 2-3 days, what do they show against the JD, and what are their risks?

### Takeaway
The best-scoped choice for this JD is archetype (a), VN cross-sectional factor research (IC, quantile spreads, cost-aware long-only backtest), extended with a thin slice of (b) (LightGBM ranking vs a linear factor-combo baseline under walk-forward CV with SHAP) and a light "alpha DSL + DuckDB" layer from (f). That covers every "What you will do" bullet and most nice-to-haves. Crypto (c) is the low-data-risk fallback. Pairs trading on VN cash equities (d) and VN30F intraday (e) are risky: no shorting on VN cash equities makes (d) non-implementable, and free intraday VN30F history is hard to get.

### Cited Findings
- *101 Formulaic Alphas* (Kakushadze, 2016) gives 101 explicit formulas as code, with average holding periods of ~0.6-6.4 days and low average pairwise correlation (15.9%). Returns correlate strongly with volatility but show no significant dependence on turnover — [arXiv 1601.00991](https://arxiv.org/abs/1601.00991)
- A reference Python implementation of Alpha101 exists (887 stars; last push 2019-03-07, so treat it as reference only) — [GitHub yli188/WorldQuant_alpha101_code](https://github.com/yli188/WorldQuant_alpha101_code)
- WorldQuant BRAIN "Fast Expression" operators (`ts_rank`, `group_neutralize`, `decay`, ...) are documented publicly only in secondary sources. `ts_rank` is a time-series percentile rank over d days; `group_neutralize` subtracts the group mean. One guide gives decay as `(today + decay*yesterday)/(1+decay)` and notes high decay lowers turnover. No official reference was found — [phandas operators guide](https://phandas.readthedocs.io/guide/operators_guide.html), [Scribd alpha creation guide](https://www.scribd.com/document/932554580/Comprehensive-Alpha-Creation-Guide)
- LLM-driven formulaic-alpha mining is an active 2025-2026 research topic (multi-agent alpha generation, CosmosAlpha, AlphaLogics) — [arXiv 2511.13614](https://arxiv.org/pdf/2511.13614), [arXiv 2611.04555](https://arxiv.org/pdf/2611.04555), [arXiv 2603.20247](https://arxiv.org/pdf/2603.20247); RD-Agent-Quant: [GitHub microsoft/RD-Agent](https://github.com/microsoft/RD-Agent)
- VN market microstructure: HOSE daily price limit ±7% (HNX ±10%), T+2 settlement, 0.1% tax on sell value. A March 2026 MoF proposal concerns a 20% tax on unlisted securities gains, not yet confirmed as enacted — [POEMS Vietnam](https://www.poems.com.sg/markets/vietnam-hose-hnx/?product=stocks), [HSC HSX regulations](https://hsc.com.vn/en/transaction-regulations/hsx-trading-regulations.html), [Vietstock Mar 2026](https://en.vietstock.vn/2026/03/mof-proposes-20-per-cent-tax-on-unlisted-securities-transfers-36-630103.htm)
- VN daily equity data is free and reachable without keys via Yahoo (`<TICKER>.VN`, 2015-2025 daily with adjclose; VN30 ETF `E1VFVN30.VN` as benchmark proxy; VN-Index itself unavailable). vnstock gen 6 needs a user-registered broker Open API key — see Q1 findings: [vnstocks.com onboarding](https://vnstocks.com/files/vibe-onboarding.md); Yahoo test by this researcher
- Binance USD-M funding-rate history is free in bulk from 2020-01 (BTCUSDT), alongside klines, mark/index/premium klines and daily metrics — [data.binance.vision S3 listing](https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/)
- skfolio provides `WalkForward` and `CombinatorialPurgedCV`, usable for archetype (b) without writing purging logic — [skfolio API](https://skfolio.org/api.html)
- ML4T 3rd edition frames walk-forward CV as "the discipline that anchors Chapters 7 to 20". It separates exploration from confirmation (an "evidence boundary") and uses the Deflated Sharpe Ratio and White's Reality Check for multiple testing — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- The Deflated Sharpe Ratio (Bailey & López de Prado, JPM 40(5):94-107, 2014) corrects the max-of-N-trials Sharpe for selection bias and non-normal returns. The companion "Probability of Backtest Overfitting" paper appeared in J. Computational Finance (2017) — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551), [ML4T multiple testing notebook](https://www.github.com/stefan-jansen/machine-learning-for-trading/blob/main/08_ml4t_workflow/01_multiple_testing)
- Career guidance: interviewers "have seen a thousand 'LSTM predicts stock prices' repos", and "honest negative results are often more impressive". A recommended project type is an "alpha research project: signal hypothesis, backtest, and robustness checks" — [QuantVault](https://quantvault.org/quant-finance-portfolio-projects.html)
- A project invites detailed follow-up questions on methodology, assumptions and limitations — [QuantVault](https://quantvault.org/quant-finance-portfolio-projects.html); see also [QuantNet thread](https://www.quantnet.com/threads/projects-idea-for-students-going-into-quant-field.53603/)

### Inferences

**Budget assumption:** 2-3 calendar days ≈ 20-28 focused hours, with an AI coding agent doing most typing. Hours below are wall-clock for the human+agent pair, including debugging and reading results.

**(a) VN cross-sectional factor research** (momentum 12-1, short-term reversal 5d, low-vol, Amihud illiquidity/turnover, size proxy via price×volume, plus ~5-10 Alpha101 formulas)
- Hours: universe + data pull + cleaning (Yahoo `.VN`, ~100-300 HOSE/HNX tickers, liquidity filter, holiday/zero-volume handling) 3-4h; operator library + factors 3h; IC/RankIC, ICIR, IC decay, quantile returns, turnover (own code + alphalens cross-check) 3h; long-only top-quintile vs E1VFVN30 with costs (0.15% commission each side assumed + 0.1% sell tax, T+1 execution, ±7% limit-lock skip) 3h; robustness (subperiods 2015-19/2020-22/2023-25, cost sensitivity, DSR, neutralizing by size or sector) 3h; tests/CI 2h; write-up 3-4h. Total ≈ 20-22h.
- Shows: alpha-signal identification and validation, factor analysis, backtesting, statistics, market-data handling, VN-market awareness (T+2, limits, no shorting).
- Risks: survivorship bias (Yahoo carries only listed tickers; delisted names are missing, so state it as a limitation); questionable adjustments for VN stock dividends; small universe means noisy IC; sector labels not free on Yahoo (hand-map ~10 sectors for the top ~100 names, or skip sector neutralization). Overall data risk is low to medium.
- If no alpha: report gross vs net IC and spreads, a cost break-even table, decay curves, and DSR across all N factors tried.

**(b) ML alpha model: LightGBM ranking with walk-forward / purged CV + SHAP vs linear factor-combo baseline**
- Hours, as an add-on to (a) with its features reused: label construction (forward 5d/20d rank return) 1h; walk-forward or `CombinatorialPurgedCV` split with embargo 2h; baseline (equal-weight z-score combo, IC-weighted combo, ridge) 1.5h; LightGBM `lambdarank` or regression on ranks + small Optuna search 2-3h; SHAP and feature importance stability across folds 1.5h; portfolio from predictions via the same backtester 1h. Total ≈ 9-10h on top of (a). Standalone it is ≈ 22h.
- Shows: the JD's "machine learning" and "statistical methods" bullets, ML hygiene (purging, embargo, out-of-sample), interpretability.
- Risks: overfitting with a tiny cross-section (100-300 names × ~10 years); ML may not beat the linear combo. That result is fine and worth reporting, because "simple baseline wins" is a credible finding. Keep hyperparameter trials logged, since they feed the trial count for DSR.

**(c) Crypto cross-sectional / time-series on Binance perps (momentum, funding-rate carry, basis)**
- Hours: bulk download + parse (klines + fundingRate for the top ~50-100 USDT perps) 2-3h; factors (momentum, funding carry, volatility, basis from premium index) 3h; IC/quantile analysis 3h; long-short dollar-neutral backtest with funding cashflows + taker fees 3-4h; robustness 3h; write-up 3-4h. Total ≈ 18-20h.
- Shows: the same research skills; long-short is implementable here, unlike VN cash equities. Data is clean, free, checksummed and 24/7.
- Risks: relevance if the employer trades VN equities (unknown); regime dependence (2021 bull, 2022 bear); survivorship if delisted perps are missing; funding timestamps must be aligned carefully (funding every 8h, a classic look-ahead trap). Data risk is low.

**(d) Pairs trading / stat-arb with cointegration on VN banks or real estate**
- Hours: data 2h; pair screening (Engle-Granger/Johansen via statsmodels/arch, half-life via OU/AR(1)) 3h; rolling or Kalman hedge ratio 2-3h; z-score entry/exit backtest 3h; multiple-testing control on pair selection, out-of-sample pair stability 3h; write-up 3h. Total ≈ 16-18h.
- Shows: time-series econometrics and the JD's "mathematical models" bullet.
- Risks: retail short selling of VN cash equities is effectively unavailable (prior knowledge, not verified this session; see Gaps), so the strategy is not implementable as stated. Workarounds: long-only "relative value rotation" within the pair, or hedging with VN30F. Few candidate pairs plus heavy multiple testing means cointegration often breaks out of sample. Factor-analysis coverage is weaker.

**(e) VN30F intraday / time-series strategy**
- Hours: data acquisition is the blocker. Free deep intraday VN30F history needs a vnstock gen-6 broker key or scraping, which could cost the whole first day. Then continuous-contract roll 2h, features + strategy 4h, backtest with tick size, fees and overnight risk 4h, robustness and write-up 6h. Total ≈ 20-28h with high variance.
- Shows: time-series analysis, futures mechanics, local-market relevance (possibly the employer's actual product).
- Risks: data unavailability is high; a single instrument means low statistical power, and intraday results are fragile to cost assumptions. Recommend it only if the user already has a data source or broker API key.

**(f) "Alpha factory" mini-framework** (expression DSL in WorldQuant BRAIN style + evaluator + DuckDB/SQL feature store + C++ kernel)
- Hours: DSL parser (Python `ast` or a tiny recursive-descent parser) + ~20 operators 4-5h; evaluator (IC, turnover, decay, correlation to existing alphas, a "submission" scorecard) 3h; DuckDB store (prices/features/alpha values as Parquet + SQL views, point-in-time joins) 2h; C++ kernel (e.g. `ts_rank` / rolling correlation or the backtest PnL loop via nanobind + scikit-build-core) 4-6h, more on Windows if MSVC setup fails; tests 2h; write-up 3h. Total ≈ 18-21h before any research findings.
- Shows: every nice-to-have (C++, SQL, alpha research) and engineering maturity.
- Risks: it reads as engineering rather than research unless paired with real findings from (a); C++ toolchain friction on Windows; scope creep. Best as a thin layer under (a): DSL + DuckDB ~5h, with C++ as an optional stretch.

**Additional archetype worth considering: (g) replication-first anomaly study.** Replicate 3-5 documented anomalies (e.g. momentum, short-term reversal, low-vol, MAX effect) on VN data with pre-registered hypotheses. This gives the "reference to explain your work against" that QuantVault recommends ([QuantVault](https://quantvault.org/quant-finance-portfolio-projects.html)). It is essentially (a) with a stronger framing and lower risk of "no result", because replication failures are publishable findings.

**JD coverage matrix** (S = strong, P = partial, - = none)

| JD item | (a) VN factors | (b) ML rank | (c) Crypto | (d) Pairs | (e) VN30F | (f) Alpha factory | Recommended (a)+(b)+thin (f) |
|---|---|---|---|---|---|---|---|
| Research/develop strategies | S | S | S | S | S | P | S |
| Identify and validate alpha signals | S | S | S | P | P | S | S |
| Backtesting | S | S | S | S | S | P | S |
| Factor analysis | S | P | S | - | - | S | S |
| Stats / math models / ML | P | S | P | S | P | P | S |
| Probability, linear algebra, optimization | P | P | P | P | P | - | P (add a mean-variance or risk-parity step via skfolio for S) |
| Python + data analysis | S | S | S | S | S | S | S |
| Time-series (nice-to-have) | P | P | S | S | S | P | P |
| C++ (nice-to-have) | - | - | - | - | - | S | P (optional kernel) |
| SQL (nice-to-have) | - | - | P | - | - | S | S (DuckDB) |
| Financial market data | S | S | S | S | S | P | S |
| VN-market relevance | S | S | - | S | S | P | S |
| Data-availability risk | Low-Med | Low-Med | Low | Low-Med | High | Low | Low-Med |

**Making a "no significant alpha" result look strong:**
1. Pre-register hypotheses in the README before results: the factor list, horizon, universe and test statistic.
2. Report every factor tried (no cherry-picking) and give the trial count N. Apply DSR and/or a Benjamini-Hochberg correction to IC t-stats.
3. Run a power analysis with a planted signal: inject a synthetic alpha of known IC (e.g. 0.02, 0.05) into real returns and show the pipeline recovers it, which demonstrates that "no alpha" means absent, not undetected.
4. Decompose gross vs net results: "IC is significant gross but the top-quintile edge is below the 0.2-0.4% round-trip cost" is a real, interviewable finding.
5. Show decay and turnover curves, regime splits and capacity notes.
6. Close with a "what I would try next" section (better data: fundamentals, sector labels, intraday).

### Gaps
- The employer's asset focus (VN equities vs VN30F vs crypto) is unknown, and it materially changes which archetype is most relevant. Worth asking the user. The job poster's headline ("Founder [employer] | AI Engineer") hints at a trading-bot product but does not settle the market.
- VN short-selling rules as of Dec 2026 were not verified this session. Prior knowledge says retail covered short selling of cash equities is not yet operational, which needs confirmation.
- No verified free source for VN sector classification or for delisted-ticker histories (survivorship-free universe).
- Realistic VN brokerage commission levels for 2026 were not sourced; the 0.15% per side above is an assumption to state explicitly in the write-up.
- Hour estimates are this researcher's judgment, not sourced benchmarks.

## Q3. What makes a public quant research repo and write-up stand out?

### Takeaway
Strong public quant repos share four traits: a pinned, one-command reproducible environment (uv.lock and/or Docker plus an install verifier); a clear research narrative (hypothesis, data, method, results, robustness, limitations); explicit out-of-sample and multiple-testing discipline; and CI that runs tests and notebooks. The ML4T 3rd edition repo is the current reference model. Reviewers value honest skepticism over high Sharpe numbers.

### Cited Findings
- The ML4T 3rd edition repo (22,409 stars, pushed 2026-12-16) has 27 chapters and nine case studies "rebuilt from the ground up around one end-to-end workflow" — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- Its reproducibility setup: dependencies pinned via `pyproject.toml` + `uv.lock`; a Docker path that "carries every dependency and needs no compiler"; a `verify_installation.py` that reports PASS/FAIL per component; `data/download_all.py --free-only` (~4 GB); and `tests/` running "Papermill notebook execution + unit guards, run in CI" — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- ML4T 3rd edition's stack names Polars, PyTorch, LightGBM, XGBoost, CatBoost, Optuna, Plotly, Jupytext and Papermill, plus its own `ml4t-*` companion packages (data, engineer, models, diagnostic, backtest, live). It does not mention alphalens, zipline or vectorbt — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- ML4T benchmarks storage formats including Parquet and DuckDB (with kdb+ and TimescaleDB) in Ch. 2 — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- Qlib's pattern is a declarative YAML workflow run by `qrun` covering dataset building, model training, backtest and evaluation, with standardized factor sets (Alpha158/Alpha360) and reported IC-style and portfolio metrics with and without cost — [GitHub qlib](https://github.com/microsoft/qlib)
- Robot Wealth's process: "hypothesis first, then data, then backtest. Most people do it backwards." Also: "Each tweak is another implicit hypothesis test", and without a mechanism you cannot tell a drawdown from a dead edge — [Robot Wealth bootcamp](https://robotwealth.com/bootcamp), [Robot Wealth blog](https://robotwealth.com/page/2) (promotional material; treat as practitioner opinion)
- Interviewers dislike generic "LSTM predicts stock prices" repos, value honest negative results, and recommend resume bullets as "Action + Method + Constraint + Result" — [QuantVault](https://quantvault.org/quant-finance-portfolio-projects.html)
- Multiple-testing correction (DSR, PSR, PBO) is the standard reference for reporting backtests after many trials — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551)

### Inferences
- **Suggested repo layout** (ML4T-inspired, scaled down):
  - `README.md`: one-paragraph abstract, a key-results table, one headline chart, quickstart in 3 commands, and a findings + limitations summary
  - `pyproject.toml` + `uv.lock`; `Makefile` or `justfile` (Windows: `just` or `uv run` scripts) with targets `data`, `features`, `research`, `backtest`, `report`, `test`
  - `configs/` (YAML: universe, dates, costs, factor list; this doubles as the "pre-registration")
  - `src/<pkg>/` with `data/` (download, clean, calendar), `factors/` (operators + factor definitions), `eval/` (IC, quantiles, turnover, decay, DSR), `backtest/` (weights engine, costs), `models/` (walk-forward, LightGBM, baselines), `report/`
  - `notebooks/` (exploration only, numbered, paired via Jupytext or replaced by marimo); `reports/` (rendered `research_report.md` or HTML via Quarto; figures/)
  - `tests/` (unit + property + leakage tests); `data/` git-ignored, with `data/README.md` giving provenance plus a small cached sample (e.g. a 20-ticker parquet) so CI runs offline
  - `.github/workflows/ci.yml` running `uv sync --locked`, `pytest`, and a fast smoke run of the pipeline on the cached sample
- **Research report format** (`reports/research_report.md`, 4-8 pages): (1) TL;DR with the numbers; (2) hypotheses and economic rationale (pre-registered); (3) data and universe, with known biases (survivorship, adjustments); (4) methodology (signal definitions, timing convention, CV scheme, cost model); (5) results (IC table, quantile bars, cumulative long-short and long-only vs benchmark, turnover); (6) robustness (subperiods, cost sensitivity, parameter neighborhoods, DSR with trial count); (7) limitations and threats to validity; (8) next steps. Put a "timing convention" diagram near the top; reviewers look for it.
- **Reviewer heuristics to satisfy in the first 60 seconds:** a results table with net-of-cost numbers; explicit out-of-sample dates; a stated trial count; a green CI badge; `uv sync && make all` reproducibility. Avoid "Sharpe 4.5" headlines without cost and OOS context, which read as bugs.

### Gaps
- Did not retrieve Hudson & Thames' or QuantPedia's write-up templates directly (out of tool budget). The structure above is synthesized from ML4T, Qlib and Robot Wealth.
- No primary r/quant thread was retrieved; career advice comes from QuantVault/QuantNet-type secondary sources.
- The quantymacro "personal projects guide" (Part I) contains no concrete criteria; the promised examples are in a Part II that was not retrieved — [quantymacro substack](https://quantymacro.substack.com/p/personal-projects-guide)

## Q4. Testing ideas specific to quant research code

### Takeaway
The highest-value tests for a 2-3 day quant repo are: (1) prefix and truncation invariance, which proves no look-ahead; (2) a planted-signal recovery test on synthetic data; (3) property-based accounting invariants for the backtester (via hypothesis); (4) a cross-engine zero-cost equivalence test against vectorbt or bt; and (5) CV split-hygiene tests (purge, embargo, no overlap). Together these take about 2-3 hours and are the strongest credibility signal in the repo.

### Cited Findings
- **Truncation test:** recompute signals on data cut at an earlier date; if past signals change, the signal looks into the future. This maps directly onto a pytest comparing full-history vs prefix computations — [algolab.co.kr (Korean)](https://algolab.co.kr/blog/lookahead-bias-backtest-detection-2026)
- **Timing rule:** "a signal computed at time t can only trade at t+1" — [DEV: detect lookahead bias checklist](https://dev.to/tradevodata/how-to-detect-lookahead-bias-in-a-backtest-a-practical-checklist-2cb6)
- **Static checks:** flag rolling windows without `.shift(1)` and any negative shifts as likely look-ahead — [gist LCRAFTZ](https://gist.github.com/LCRAFTZ/4ea539b6c607dee776fb8e9baf86eee3)
- **As-of shift check:** shift the as-of date back by a fixed number of days and rerun as an independent sanity check — [DEV: point-in-time correctness](https://dev.to/tickdistill/what-is-point-in-time-correctness-why-no-look-ahead-makes-or-breaks-a-backtest-2fd6)
- **Production precedent:** freqtrade ships a `lookahead-analysis` command that "internally chains backtests and pokes at the strategy to provoke it to show look ahead bias" — [freqtrade docs via codeclimate](https://codeclimate.com/github/freqtrade/freqtrade/docs/lookahead-analysis.md/source)
- **Cross-engine test:** independent engines agree exactly at zero transaction cost (0.000% divergence), so a zero-cost equivalence test against a reference library is a sound regression test. Cost handling is where engines differ, so cost logic deserves its own unit tests — [arXiv 2603.20319](https://arxiv.org/abs/2603.20319)
- **Notebook CI:** ML4T runs notebooks under Papermill plus "unit guards" in CI — [GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)
- **Libraries:** hypothesis (with numpy/pandas extras) is current at 6.177.0 — [PyPI hypothesis](https://pypi.org/project/hypothesis/); skfolio's `CombinatorialPurgedCV`/`WalkForward` can serve as reference splitters — [skfolio API](https://skfolio.org/api.html)

### Inferences
Concrete test list (each roughly 10-30 minutes with an AI agent):
1. `test_no_lookahead_prefix_invariance`: for each factor f, compute `f(data)` and `f(data.loc[:t])` for random t, and assert they are equal on the overlap. A variant perturbs all rows after t with noise and asserts values up to t are unchanged; this catches centered rolling windows and `shift(-k)`.
2. `test_positions_lag_signals`: the backtester must use weights decided at t-1 for returns on t. Feed a signal equal to tomorrow's return (a deliberate leak) and assert the engine-level guard yields a non-absurd Sharpe, or that the engine applies the shift itself. A pure leak through a correct engine should not produce Sharpe > 10.
3. `test_leaky_strategy_is_caught`: a regression test that a known-leaky factor (e.g. `close.shift(-1)`) fails test 1, which proves the test has teeth.
4. `test_planted_signal_recovered`: synthetic panel with returns `r = β·s + ε` with known IC (e.g. 0.05) and a fixed seed. Assert the measured IC is within tolerance and that the top-minus-bottom quantile spread is positive and significant; with β = 0, assert the IC t-stat is insignificant (false-positive check).
5. Property tests (hypothesis) on the backtester:
   - Zero weights give zero PnL and zero cost.
   - Constant weights with zero cost give PnL equal to the weighted asset returns.
   - Cost is monotonic in turnover.
   - Doubling the weights doubles gross PnL.
   - Long-only weights sum to ≤ 1 and are ≥ 0.
   - The equity curve satisfies NAV_t = NAV_{t-1}·(1 + r_p,t), with no NaN propagation.
   - Results are invariant to column order (asset permutation).
6. `test_zero_cost_matches_reference_engine`: run the same weight matrix through vectorbt (`from_orders`/`from_weights`-style API) or bt and assert equity curves match to 1e-10 at zero cost.
7. CV hygiene:
   - For every walk-forward fold, max(train label end date) + embargo < min(test date).
   - No index overlap between train and test.
   - Purge removes samples whose label window overlaps test.
8. Determinism: fixed seeds for numpy, LightGBM (`seed`, `deterministic=True`) and Optuna samplers; assert two runs produce identical metrics on the cached sample.
9. Data-contract tests: no duplicate (date, ticker), monotonic dates, adjclose > 0, flagged rows where |daily return| exceeds the ±7% HOSE band (signals an adjustment issue or HNX/UPCoM listing), and trading-calendar alignment.

### Gaps
- No published pytest suite for look-ahead testing was found to cite as a template; the test designs above are this researcher's synthesis of the cited techniques.
- LightGBM's exact deterministic-mode flags for 4.7.0 were not re-verified against its docs this session.
- vectorbt 1.2.x's exact API for weight-based orders was not verified; check the docs before writing test 6.
