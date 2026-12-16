-- long(date, symbol, value, tradable, on_hose); params: $min_value, $min_history, $window, $n
-- Everything is measured through the previous session; a symbol must have traded and been on
-- HOSE in that session.
WITH x AS (
    SELECT date, symbol,
        sum(tradable::INT) OVER (
            PARTITION BY symbol ORDER BY date
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS n_hist,
        median(value) OVER (
            PARTITION BY symbol ORDER BY date
            ROWS BETWEEN $window PRECEDING AND 1 PRECEDING) AS med_value,
        lag(tradable) OVER w AS prev_tradable,
        lag(on_hose) OVER w AS prev_on_hose,
        date = min(date) OVER (PARTITION BY date_trunc('month', date)) AS pick_day
    FROM long
    WINDOW w AS (PARTITION BY symbol ORDER BY date)
)
SELECT date, symbol FROM x
WHERE pick_day AND n_hist >= $min_history AND med_value >= $min_value
    AND prev_tradable AND prev_on_hose
QUALIFY row_number() OVER (PARTITION BY date ORDER BY med_value DESC, symbol) <= $n
