-- long(date, symbol, close, volume, tradable, band): per-row flags used by quality_report
SELECT date, symbol, band,
    close / lag(close) OVER w - 1 AS ret,
    (NOT tradable AND lag(tradable) OVER w AND lead(tradable) OVER w) AS miss,
    (volume > 0 AND close = lag(close) OVER w) AS same
FROM long
WINDOW w AS (PARTITION BY symbol ORDER BY date)
