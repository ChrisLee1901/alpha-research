-- long(date, symbol, value, tradable); params: $min_value, $min_history, $window, $n
WITH x AS (
    SELECT date, symbol,
        sum(tradable::INT) OVER (PARTITION BY symbol ORDER BY date) AS n_hist,
        median(value) OVER (
            PARTITION BY symbol ORDER BY date
            ROWS BETWEEN $window PRECEDING AND 1 PRECEDING) AS med_value,
        date = min(date) OVER (PARTITION BY date_trunc('month', date)) AS pick_day
    FROM long
)
SELECT date, symbol FROM x
WHERE pick_day AND n_hist >= $min_history AND med_value >= $min_value
QUALIFY row_number() OVER (PARTITION BY date ORDER BY med_value DESC, symbol) <= $n
