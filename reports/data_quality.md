# Data quality report

Run date: 2026-12-16; last data date: 2026-12-16; panel 4206 dates x 642 symbols.

## (a) Primary (VCI) vs SSI chart vs Yahoo daily returns

Sample: 26 symbols (HDB, VIX, FPT, VPB, VHM, TCB, VIC, SSI, HPG, SHB, MBB, VCI, VND, MWG, TPB, VCB, MSB, ACB, VSC, CTG, TMW, BBC, TLT, BST, BDB, STB). Skipped (fetch/parse failure): {'ssi': 1, 'yahoo': 5}. Symbols with corr < 0.99 vs any source (primary = VCI, adjusted): 24.

Median across symbols:

| source | corr | pct_gt_0.5% | mae |
| --- | --- | --- | --- |
| ssi | 0.9956 | 0.0062 | 0.0005 |
| yahoo | 0.9127 | 0.0779 | 0.0021 |

Per symbol:

| symbol | source | n | corr | pct_gt_0.5% | mae |
| --- | --- | --- | --- | --- | --- |
| HDB | ssi | 2224 | 0.9956 | 0.004 | 0.0005 |
| HDB | yahoo | 2222 | 0.8636 | 0.0779 | 0.0022 |
| VIX | ssi | 3951 | 0.9913 | 0.126 | 0.0021 |
| VIX | yahoo | 1478 | 0.9127 | 0.1258 | 0.0041 |
| FPT | ssi | 4203 | 0.9981 | 0.0033 | 0.0003 |
| FPT | yahoo | 4170 | 0.9114 | 0.0609 | 0.0013 |
| VPB | ssi | 2319 | 0.9963 | 0.0034 | 0.0004 |
| VPB | yahoo | 2318 | 0.9168 | 0.0897 | 0.0021 |
| VHM | ssi | 2136 | 0.9969 | 0.0023 | 0.0002 |
| VHM | yahoo | 2136 | 0.9233 | 0.0955 | 0.0023 |
| TCB | ssi | 2129 | 0.9956 | 0.0023 | 0.0004 |
| TCB | yahoo | 2125 | 0.9238 | 0.0932 | 0.002 |
| VIC | ssi | 4201 | 0.9975 | 0.0045 | 0.0002 |
| VIC | yahoo | 3643 | 0.9123 | 0.0598 | 0.0016 |
| SSI | ssi | 4203 | 0.9973 | 0.0045 | 0.0006 |
| SSI | yahoo | 4170 | 0.8933 | 0.0667 | 0.0017 |
| HPG | ssi | 4203 | 0.9919 | 0.05 | 0.0011 |
| HPG | yahoo | 4170 | 0.9189 | 0.0578 | 0.0014 |
| SHB | ssi | 4202 | 0.9953 | 0.0121 | 0.001 |
| SHB | yahoo | 2976 | 0.8116 | 0.1448 | 0.0039 |
| MBB | ssi | 3749 | 0.991 | 0.0136 | 0.0009 |
| MBB | yahoo | 3746 | 0.928 | 0.0595 | 0.0014 |
| VCI | ssi | 2345 | 0.9987 | 0.0064 | 0.0004 |
| VCI | yahoo | 2345 | 0.9443 | 0.1019 | 0.0024 |
| VND | ssi | 4135 | 0.9956 | 0.0268 | 0.001 |
| VND | yahoo | 2315 | 0.7577 | 0.1248 | 0.0041 |
| MWG | ssi | 3079 | 0.9973 | 0.0062 | 0.0002 |
| MWG | yahoo | 3076 | 0.949 | 0.0705 | 0.0015 |
| TPB | ssi | 2155 | 0.9976 | 0.006 | 0.0004 |
| TPB | yahoo | 2153 | 0.8948 | 0.085 | 0.0021 |
| VCB | ssi | 4201 | 0.9967 | 0.0057 | 0.0003 |
| VCB | yahoo | 4170 | 0.9217 | 0.0568 | 0.0012 |
| MSB | ssi | 1489 | 0.9997 | 0.0 | 0.0004 |
| MSB | yahoo | 1489 | 0.8902 | 0.1068 | 0.0025 |
| ACB | ssi | 4200 | 0.9939 | 0.0043 | 0.0007 |
| ACB | yahoo | 1499 | 0.8394 | 0.0967 | 0.0022 |
| VSC | ssi | 4194 | 0.9965 | 0.0074 | 0.0006 |
| VSC | yahoo | 3643 | 0.8931 | 0.0727 | 0.0022 |
| CTG | ssi | 4203 | 0.9955 | 0.0045 | 0.0004 |
| CTG | yahoo | 4170 | 0.9466 | 0.0571 | 0.0013 |
| TMW | ssi | 314 | 0.9931 | 0.035 | 0.0026 |
| BBC | ssi | 3500 | 0.9929 | 0.0103 | 0.0004 |
| TLT | ssi | 2548 | 0.9778 | 0.0742 | 0.0027 |
| BST | ssi | 1620 | 0.9805 | 0.1093 | 0.0031 |
| BDB | ssi | 617 | 0.9701 | 0.1929 | 0.0061 |
| STB | yahoo | 4170 | 0.9459 | 0.0655 | 0.0015 |

## (b) Missing bars between tradable days

3057 (symbol, date) cells have no bar while the previous and next sessions do.

## (c) Returns exceeding band + 0.005

4123 returns. Largest 20:

| date | symbol | ret | band |
| --- | --- | --- | --- |
| 2021-05-20 | HHR | 5.402 | 0.15 |
| 2020-04-10 | PSG | 2.0 | 0.15 |
| 2020-06-12 | PSG | 2.0 | 0.15 |
| 2017-02-20 | MCI | 1.0968 | 0.15 |
| 2019-05-10 | V15 | 1.0 | 0.15 |
| 2020-05-15 | SGO | 1.0 | 0.15 |
| 2020-06-05 | CTA | 1.0 | 0.15 |
| 2020-06-19 | CTA | 1.0 | 0.15 |
| 2020-03-06 | CTN | 1.0 | 0.15 |
| 2020-05-22 | S96 | 1.0 | 0.15 |
| 2020-12-11 | HDO | 1.0 | 0.15 |
| 2020-01-03 | V11 | 1.0 | 0.15 |
| 2020-05-22 | V11 | 1.0 | 0.15 |
| 2020-02-28 | KHL | 1.0 | 0.15 |
| 2020-04-24 | KHL | 1.0 | 0.15 |
| 2013-05-21 | TS4 | 0.9437 | 0.15 |
| 2021-01-08 | HHR | 0.875 | 0.15 |
| 2021-01-25 | HHR | 0.875 | 0.15 |
| 2021-02-18 | HHR | 0.875 | 0.15 |
| 2021-07-20 | HHR | -0.8667 | 0.15 |

## (d) Stalled prices

218 runs of >= 10 sessions with unchanged close and volume > 0 across 120 symbols; longest 35.

## Largest 3 band breaches per sample symbol, across sources (close, VND)

BDB, ret -0.1695 on 2016-03-21:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2016-03-17 | 2903.8 | nan |
| 2016-03-18 | 2903.8 | nan |
| 2016-03-21 | 2411.6 | 2410.0 |
| 2016-03-22 | 2411.6 | nan |
| 2016-03-23 | 2411.6 | nan |

TLT, ret -0.3969 on 2020-01-22:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2020-01-20 | 12819.4 | nan |
| 2020-01-21 | 12819.4 | nan |
| 2020-01-22 | 7731.3 | 7730.0 |
| 2020-01-30 | 7731.3 | nan |
| 2020-01-31 | 7268.7 | 7270.0 |

TLT, ret -0.3947 on 2022-07-21:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2022-07-19 | 12371.3 | nan |
| 2022-07-20 | 12371.3 | nan |
| 2022-07-21 | 7487.9 | 7490.0 |
| 2022-07-22 | 7487.9 | nan |
| 2022-07-25 | 7487.9 | nan |

TLT, ret -0.3981 on 2023-03-23:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2023-03-21 | 16766.4 | nan |
| 2023-03-22 | 16766.4 | nan |
| 2023-03-23 | 10092.4 | 10090.0 |
| 2023-03-24 | 9766.8 | 9770.0 |
| 2023-03-27 | 9766.8 | 9770.0 |

TMW, ret -0.4000 on 2011-12-21:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2011-12-19 | 1859.2 | nan |
| 2011-12-20 | 1859.2 | nan |
| 2011-12-21 | 1115.5 | 1120.0 |
| 2011-12-22 | 1115.5 | nan |
| 2011-12-23 | 1115.5 | nan |

TMW, ret 0.4000 on 2013-03-22:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2013-03-20 | 1032.9 | nan |
| 2013-03-21 | 1032.9 | nan |
| 2013-03-22 | 1446.0 | 1450.0 |
| 2013-03-25 | 1446.0 | nan |
| 2013-03-26 | 1446.0 | nan |

TMW, ret 0.4000 on 2015-11-23:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2015-11-19 | 5371.0 | nan |
| 2015-11-20 | 5371.0 | nan |
| 2015-11-23 | 7519.4 | 7520.0 |
| 2015-11-24 | 6445.2 | 6450.0 |
| 2015-11-25 | 6445.2 | nan |

VHM, ret 0.2089 on 2014-09-30:

| date | vci(primary) | ssi | yahoo |
| --- | --- | --- | --- |
| 2014-09-26 | 16378.9 | nan | nan |
| 2014-09-29 | 16378.9 | nan | nan |
| 2014-09-30 | 19800.6 | nan | nan |
| 2014-10-01 | 21763.8 | nan | nan |
| 2014-10-02 | 23923.4 | nan | nan |

VHM, ret 0.4000 on 2015-06-10:

| date | vci(primary) | ssi | yahoo |
| --- | --- | --- | --- |
| 2015-06-08 | 10657.5 | nan | nan |
| 2015-06-09 | 10657.5 | nan | nan |
| 2015-06-10 | 14920.5 | nan | nan |
| 2015-06-11 | 13462.1 | nan | nan |
| 2015-06-12 | 13181.7 | nan | nan |

VHM, ret 0.3125 on 2016-03-01:

| date | vci(primary) | ssi | yahoo |
| --- | --- | --- | --- |
| 2016-02-25 | 8974.8 | nan | nan |
| 2016-02-26 | 8974.8 | nan | nan |
| 2016-03-01 | 11779.4 | nan | nan |
| 2016-03-02 | 12901.2 | nan | nan |
| 2016-03-03 | 14836.4 | nan | nan |

VIX, ret -0.1652 on 2010-10-27:

| date | vci(primary) | ssi | yahoo |
| --- | --- | --- | --- |
| 2010-10-25 | 915.5 | 920.0 | nan |
| 2010-10-26 | 965.9 | 970.0 | nan |
| 2010-10-27 | 806.3 | 810.0 | nan |
| 2010-10-28 | 755.9 | 760.0 | nan |
| 2010-10-29 | 705.5 | 710.0 | nan |

VIX, ret 0.1562 on 2013-11-25:

| date | vci(primary) | ssi | yahoo |
| --- | --- | --- | --- |
| 2013-11-21 | 583.5 | 580.0 | nan |
| 2013-11-22 | 583.5 | 630.0 | nan |
| 2013-11-25 | 674.6 | 670.0 | nan |
| 2013-11-26 | 674.6 | 670.0 | nan |
| 2013-11-27 | 610.8 | 610.0 | nan |

## Download manifest

status: {'ok': 644, 'empty': 12}; symbols with duplicate dates in latest fetch: ['VNINDEX']


SSI-chart fallback (VCI had no data), 37 symbols: VIS, VHI, VDM, UTT, TS5, TAC, T12, SVL, SON, PYU, PDT, NNQ, MXC, MEG, KSS, IPH, HUX, HTK, HNE, HLE, HGR, HGC, HGA, HAW, HAB, GTK, GQN, DX2, DSV, DSN, DNB, DKH, CT5, BXT, BUD, BPW, BLU


## Value reconstruction

442 symbols have adjustment-factor samples; 200 fall back to F=1 (value understated for adjusted history).


## Average universe size by year (symbols)

| year | 2b | 10b | 20b |
| --- | --- | --- | --- |
| 2010 | 0.0 | 0.0 | 0.0 |
| 2011 | 41.4 | 9.4 | 2.7 |
| 2012 | 49.3 | 13.8 | 4.8 |
| 2013 | 56.4 | 19.9 | 7.4 |
| 2014 | 85.6 | 39.5 | 21.2 |
| 2015 | 81.0 | 38.5 | 19.8 |
| 2016 | 105.3 | 39.9 | 17.3 |
| 2017 | 111.5 | 48.7 | 30.8 |
| 2018 | 112.8 | 58.9 | 43.2 |
| 2019 | 118.7 | 55.9 | 34.9 |
| 2020 | 139.4 | 70.0 | 46.6 |
| 2021 | 150.0 | 137.7 | 111.7 |
| 2022 | 150.0 | 142.3 | 126.2 |
| 2023 | 150.0 | 131.8 | 108.8 |
| 2024 | 150.0 | 140.0 | 117.5 |
| 2025 | 150.0 | 143.4 | 122.7 |
| 2026 | 150.0 | 128.8 | 105.6 |

2011-2013 are below the 60-symbol gate for the 2b universe: genuine low liquidity after value reconstruction; accepted by the user, prereg unchanged.


## Why VCI is the primary source

The SSI chart series is not adjusted for corporate actions at several ex-dates (checked 2026-12-16):
STB is raw piecewise. The SSI/VCI close ratio was 1.000 until 2010-07-06, 1.692 from 2010-07-07
(+68% day, VCI flat), 1.471 from 2011-08-10 (-12.6% day; the cause of STB's inferred band 0.15 in
2011) and 0.990 from 2012-02-29 (-29.6% day, where VCI moves +4.7%). ACC (+121%), SJS (+312%)
and similar symbols show the same pattern in the largest-returns list on SSI data. VCI is
backward-adjusted, so returns are continuous across these events. Adjusted history is rewritten
when a new corporate action occurs, hence every `download` refetches all history. Note
value = adjusted close x raw volume understates traded value in early years by the cumulative
adjustment factor. It is rebuilt as close x F x volume, F = raw close / adjusted close from
sampled SSI stock-info pages (one page per symbol-year 2010-2020, log-interpolated). Validation on
30 held-out symbol-years (not used to estimate F): pooled day-level absolute error median 1.7%,
p90 8.9%. F steps 10-45% at ex-dates, so value is approximate within a year.
