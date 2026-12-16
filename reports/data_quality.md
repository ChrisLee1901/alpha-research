# Data quality report

Run date: 2026-12-17; last data date: 2026-12-16; panel 4206 dates x 514 symbols.

## (a) Primary (VCI) vs SSI chart vs Yahoo daily returns

Sample: 25 symbols (VHM, FPT, TCB, VIC, VPB, SSI, HDB, VIX, SHB, HPG, MSN, MBB, BSR, VCB, STB, CTG, MWG, GEX, MSB, ACB, BBC, RDP, HSI, BDB, CYC). Skipped (fetch/parse failure): {'ssi': 1, 'yahoo': 5}. Primary (VCI) vs SSI chart: corr < 0.99 for 4 of 24 symbols (RDP, HSI, BDB, CYC). Yahoo is a weak reference (dividend-adjusted, different calendar) and is reported separately: 20 of its symbols are below 0.99.

Median across symbols:

| source | corr | pct_gt_0.5% | mae |
| --- | --- | --- | --- |
| ssi | 0.9956 | 0.0049 | 0.0004 |
| yahoo | 0.9178 | 0.0742 | 0.0019 |

Per symbol:

| symbol | source | n | corr | pct_gt_0.5% | mae |
| --- | --- | --- | --- | --- | --- |
| VHM | ssi | 2136 | 0.9969 | 0.0023 | 0.0002 |
| VHM | yahoo | 2135 | 0.9233 | 0.0956 | 0.0023 |
| FPT | ssi | 4203 | 0.9981 | 0.0033 | 0.0003 |
| FPT | yahoo | 4169 | 0.9114 | 0.0609 | 0.0013 |
| TCB | ssi | 2129 | 0.9956 | 0.0023 | 0.0004 |
| TCB | yahoo | 2124 | 0.9237 | 0.0932 | 0.002 |
| VIC | ssi | 4201 | 0.9975 | 0.0045 | 0.0002 |
| VIC | yahoo | 3642 | 0.9123 | 0.0599 | 0.0016 |
| VPB | ssi | 2319 | 0.9963 | 0.0034 | 0.0004 |
| VPB | yahoo | 2317 | 0.9168 | 0.0898 | 0.0021 |
| SSI | ssi | 4203 | 0.9973 | 0.0045 | 0.0006 |
| SSI | yahoo | 4169 | 0.8933 | 0.0667 | 0.0017 |
| HDB | ssi | 2224 | 0.9956 | 0.004 | 0.0005 |
| HDB | yahoo | 2221 | 0.8636 | 0.0779 | 0.0022 |
| VIX | ssi | 3617 | 0.9908 | 0.1208 | 0.002 |
| VIX | yahoo | 1477 | 0.9127 | 0.1259 | 0.0041 |
| SHB | ssi | 1292 | 0.9998 | 0.0 | 0.0003 |
| SHB | yahoo | 1291 | 0.9092 | 0.1084 | 0.0024 |
| HPG | ssi | 4203 | 0.9919 | 0.05 | 0.0011 |
| HPG | yahoo | 4169 | 0.9189 | 0.0578 | 0.0014 |
| MSN | ssi | 4203 | 0.9956 | 0.0052 | 0.0002 |
| MSN | yahoo | 4169 | 0.9535 | 0.059 | 0.0013 |
| MBB | ssi | 3749 | 0.991 | 0.0136 | 0.0009 |
| MBB | yahoo | 3745 | 0.928 | 0.0595 | 0.0014 |
| BSR | ssi | 473 | 1.0 | 0.0 | 0.0002 |
| BSR | yahoo | 472 | 0.8436 | 0.2373 | 0.0072 |
| VCB | ssi | 4201 | 0.9967 | 0.0057 | 0.0003 |
| VCB | yahoo | 4169 | 0.9217 | 0.0568 | 0.0012 |
| STB | yahoo | 4169 | 0.9459 | 0.0655 | 0.0015 |
| CTG | ssi | 4203 | 0.9955 | 0.0045 | 0.0004 |
| CTG | yahoo | 4169 | 0.9466 | 0.0571 | 0.0013 |
| MWG | ssi | 3079 | 0.9973 | 0.0062 | 0.0002 |
| MWG | yahoo | 3075 | 0.949 | 0.0706 | 0.0015 |
| GEX | ssi | 2215 | 0.9952 | 0.0077 | 0.0004 |
| GEX | yahoo | 2207 | 0.9258 | 0.0884 | 0.0026 |
| MSB | ssi | 1489 | 0.9997 | 0.0 | 0.0004 |
| MSB | yahoo | 1488 | 0.8902 | 0.1069 | 0.0025 |
| ACB | ssi | 1499 | 0.9999 | 0.0 | 0.0002 |
| ACB | yahoo | 1498 | 0.8393 | 0.0968 | 0.0022 |
| BBC | ssi | 3500 | 0.9929 | 0.0103 | 0.0004 |
| RDP | ssi | 3449 | 0.9887 | 0.0116 | 0.0008 |
| HSI | ssi | 2117 | 0.9411 | 0.0557 | 0.0037 |
| BDB | ssi | 480 | 0.979 | 0.0979 | 0.0045 |
| CYC | ssi | 1801 | 0.9804 | 0.02 | 0.0013 |

## (b) Missing bars between tradable days (includes zero-volume days)

28520 (symbol, date) cells have no bar while the previous and next sessions do.

## (c) Returns exceeding band + 0.005

2646 returns. Largest 20:

| date | symbol | ret | band |
| --- | --- | --- | --- |
| 2020-04-10 | PSG | 2.0 | 0.15 |
| 2020-06-12 | PSG | 2.0 | 0.15 |
| 2020-06-05 | CTA | 1.0 | 0.15 |
| 2020-06-19 | CTA | 1.0 | 0.15 |
| 2020-03-06 | CTN | 1.0 | 0.15 |
| 2020-05-22 | S96 | 1.0 | 0.15 |
| 2020-05-15 | SGO | 1.0 | 0.15 |
| 2019-05-10 | V15 | 1.0 | 0.15 |
| 2020-12-11 | HDO | 1.0 | 0.15 |
| 2020-01-03 | V11 | 1.0 | 0.15 |
| 2020-05-22 | V11 | 1.0 | 0.15 |
| 2020-02-28 | KHL | 1.0 | 0.15 |
| 2020-04-24 | KHL | 1.0 | 0.15 |
| 2013-05-21 | TS4 | 0.9437 | 0.15 |
| 2016-09-22 | V15 | 0.6667 | 0.15 |
| 2021-01-22 | V15 | 0.6667 | 0.15 |
| 2018-02-12 | VLF | 0.6667 | 0.15 |
| 2018-03-05 | VLF | 0.6667 | 0.15 |
| 2020-05-08 | V11 | -0.6667 | 0.15 |
| 2016-09-16 | PSG | 0.6667 | 0.15 |

## (d) Stalled prices

177 runs of >= 10 sessions with unchanged close and volume > 0 across 101 symbols; longest 20.

## Largest 3 band breaches per sample symbol, across sources (close, VND)

BDB, ret -0.1695 on 2016-03-21:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2016-03-17 | 2903.8 | nan |
| 2016-03-18 | 2903.8 | nan |
| 2016-03-21 | 2411.6 | 2410.0 |
| 2016-03-22 | 2411.6 | nan |
| 2016-03-23 | 2411.6 | nan |

CYC, ret -0.4242 on 2017-05-23:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2017-05-19 | nan | nan |
| 2017-05-22 | 3300.0 | 3300.0 |
| 2017-05-23 | 1900.0 | 1900.0 |
| 2017-05-24 | 1900.0 | 1900.0 |
| 2017-05-25 | 1900.0 | 1900.0 |

CYC, ret 0.2941 on 2017-12-08:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2017-12-06 | 2000.0 | 2000.0 |
| 2017-12-07 | 1700.0 | 1700.0 |
| 2017-12-08 | 2200.0 | 2200.0 |
| 2017-12-11 | 2100.0 | 2100.0 |
| 2017-12-12 | 2000.0 | 2000.0 |

CYC, ret -0.3559 on 2022-09-16:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2022-09-14 | 5900.0 | nan |
| 2022-09-15 | 5900.0 | nan |
| 2022-09-16 | 3800.0 | 3800.0 |
| 2022-09-19 | 3800.0 | nan |
| 2022-09-20 | 3800.0 | nan |

HSI, ret 0.2143 on 2017-10-16:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2017-10-12 | 1600.0 | nan |
| 2017-10-13 | 1400.0 | 1400.0 |
| 2017-10-16 | 1700.0 | nan |
| 2017-10-17 | 1700.0 | nan |
| 2017-10-18 | 1700.0 | nan |

HSI, ret -0.2000 on 2020-08-18:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2020-08-14 | 900.0 | nan |
| 2020-08-17 | 1000.0 | 1000.0 |
| 2020-08-18 | 800.0 | 800.0 |
| 2020-08-19 | 800.0 | 800.0 |
| 2020-08-20 | 900.0 | 900.0 |

HSI, ret -0.2000 on 2024-05-27:

| date | vci(primary) | ssi |
| --- | --- | --- |
| 2024-05-23 | 1400.0 | nan |
| 2024-05-24 | 1500.0 | 1230.0 |
| 2024-05-27 | 1200.0 | nan |
| 2024-05-28 | 1200.0 | nan |
| 2024-05-29 | 1200.0 | nan |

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


SSI-chart fallback (VCI had no data), 35 symbols: VIS, VHI, VDM, UTT, TS5, TAC, T12, SVL, SON, PYU, PDT, NNQ, MXC, MEG, KSS, IPH, HUX, HTK, HNE, HLE, HGR, HGC, HGA, HAW, HAB, GTK, GQN, DX2, DNB, DKH, CT5, BXT, BUD, BPW, BLU


## Value reconstruction

623 symbols have adjustment-factor samples; 19 fall back to F=1 (value understated for adjusted history).


## Average universe size by year (symbols)

| year | 2b | 10b | 20b |
| --- | --- | --- | --- |
| 2010 | 0.0 | 0.0 | 0.0 |
| 2011 | 37.4 | 8.8 | 2.4 |
| 2012 | 43.7 | 11.8 | 3.9 |
| 2013 | 51.4 | 17.5 | 6.7 |
| 2014 | 77.8 | 35.3 | 18.9 |
| 2015 | 70.6 | 34.2 | 19.2 |
| 2016 | 93.5 | 39.8 | 18.6 |
| 2017 | 98.6 | 44.8 | 29.3 |
| 2018 | 100.1 | 53.2 | 38.5 |
| 2019 | 104.7 | 50.9 | 32.9 |
| 2020 | 129.0 | 64.5 | 43.9 |
| 2021 | 150.0 | 126.9 | 100.5 |
| 2022 | 150.0 | 137.7 | 118.0 |
| 2023 | 150.0 | 124.5 | 99.2 |
| 2024 | 150.0 | 128.4 | 105.2 |
| 2025 | 150.0 | 132.3 | 110.0 |
| 2026 | 149.9 | 113.3 | 91.5 |

Years below the 60-symbol gate for the 2b universe: 2011: 37.4, 2012: 43.7, 2013: 51.4. Genuine low liquidity after value reconstruction and HOSE-period masking; accepted by the user, prereg unchanged.


## HOSE-period masking (exchange bands from SSI stock-info)

144 symbols have their pre-HOSE bars masked (first HOSE session after the first observation); 58 symbols left HOSE (bars kept, flagged off-HOSE); 140 symbols never on HOSE were dropped; 19 symbols with no classifiable row are kept and flagged unknown: TEC, SCV, SCA, PXC, MTX, MCD, LYF, KWA, KTW, IBN, HTW, HDS, DLM, DKW, DBW, CVP, CGL, BCO, AUM.

Acceptance checks (first HOSE session):

| symbol | expected | found | result |
| --- | --- | --- | --- |
| VND | 2017-08-18 | 2017-08-18 | PASS |
| VCG | 2020-12-29 | 2020-12-29 | PASS |
| ACB | 2020-12-09 | 2020-12-09 | PASS |
| SHB | 2021-10-11 | 2021-10-11 | PASS |
| FPT | always HOSE | NaT | PASS |
| VNM | always HOSE | NaT | PASS |
| REE | always HOSE | NaT | PASS |
| HPG | always HOSE | NaT | PASS |
| MWG | always HOSE | NaT | PASS |
| SSI | always HOSE | NaT | PASS |
| STB | always HOSE | NaT | PASS |
| VIC | always HOSE | NaT | PASS |
| GAS | always HOSE | NaT | PASS |
| PNJ | always HOSE | NaT | PASS |
| C21 | ever on HOSE | ever | PASS |
| PSH | ever on HOSE | ever | PASS |
| KHB | never on HOSE | ever | FAIL |
| SQC | never on HOSE | never | PASS |
| V15 | never on HOSE | ever | FAIL |
| LGM | never on HOSE | never | PASS |
| IBC | never on HOSE | ever | FAIL |
| PTN | never on HOSE | never | PASS |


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
SSI stock-info pages (one 40-session page per symbol-year, 30 Jun or the year's last bar), held
as a step from the latest sample on/before t. Validation on 30 held-out symbol-years (Oct-Nov
pages, not used to estimate F): pooled day-level absolute error median 2.8%, p90 13.9%. F steps
10-45% at ex-dates, so value is approximate within a year (overstated by actions since the sample).
