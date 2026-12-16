# CV bullets (draft, edit to your voice)

Numbers come from `reports/tables.md` (generated from `results/*.json`) and
`reports/data_quality.md`. Re-check them there after any re-run.

- Built a pre-registered alpha research pipeline on 514 HOSE stocks including delisted names
  (price panel 2010-2026, evaluation 2012-2026, point-in-time universe): 9 anomaly trials judged on fixed train/valid
  splits by Newey-West rank IC, Benjamini-Hochberg and Deflated Sharpe, with a 2023-2026 test
  set opened exactly once.
- Wrote a share-level daily backtester for Vietnamese rules (price limits, T+2, 100-share
  lots, 0.15% fees, 0.1% sell tax, ADV cap, delisting exit), validated against a vectorised
  reference and tested in CI for lookahead.
- Out of sample (2023-2026), the 2 surviving anomalies kept a positive IC (the only 2 of 9 to
  pass BH), but the long-only portfolio earned net Sharpe 0.32 (95% CI [-0.62, 1.41]) vs 0.75
  for VNINDEX; reported as an honest null.
- Compared equal-weight vs ridge vs LightGBM in walk-forward: ridge led net of costs
  (dev net Sharpe 0.75, test 0.49); LightGBM's IC did not translate, as turnover near 100% a
  week erased its edge (test net Sharpe -0.24).

## Likely interview questions

1. **Your strategy lost to the index. Why is this a good project?**
   Because the question was answered properly. Signals, signs, splits, costs and the keep/kill
   rule were committed before any real-data evaluation (`6ebc5e3`), and the test set was opened
   once. The two kept signals replicated out of sample at the IC level; the portfolio did not
   beat VNINDEX after costs. Showing that without tuning the test set is the point.

2. **How did you avoid lookahead?**
   Signal at close t, fill at close t+1, labels computed on a panel cut at each split end.
   Every factor passes a test that truncates the future and checks past values do not change.
   The universe uses data up to the previous session, and the exchange (HOSE) history is
   reconstructed so stocks are not selected using their later listing.

3. **Why did LightGBM not beat ridge?**
   On dev its IC was somewhat lower than ridge's with a similar t-stat, and its rankings change
   more week to week, so turnover was about twice ridge's. At 0.50% round-trip cost that erased
   its gross edge on dev (net Sharpe +0.06) and reversed it on test (gross 0.45, net -0.24). With
   eight weak, correlated features and a 5-day label, a linear combiner has less to overfit.

4. **What does the Deflated Sharpe tell you here?**
   It discounts the best Sharpe for the number of strategies tried (N = 13 on dev) and for
   non-normal returns. The test headline's DSR is 0.233, far from significance. N counts only
   dev strategy trials, so the true discount is, if anything, larger.

5. **What would you do next?**
   Hedge the long-only book with VN30 futures so the test isolates the cross-sectional part,
   add fundamentals, and fix the known data limits: traded value from an adjustment-factor
   approximation, VNINDEX without dividends, and a thin 2012-2013 universe.
