
-- Monthly totals built from the daily rows, with month-on-month and year-on-year change.
-- Growth uses AVERAGE DAILY figures so that 28-day and 31-day months compare fairly.
-- LAG(x, 12) looks 12 rows back, which is correct here because the daily data has no missing months.
CREATE OR REPLACE TABLE eda_monthly_from_daily AS
WITH m AS (
  SELECT ym, COUNT(*) AS n_days, SUM(volume_mn) AS volume_mn, SUM(value_cr) AS value_cr
  FROM daily_clean
  WHERE NOT is_partial_month
  GROUP BY ym
)
SELECT ym,
       n_days,
       ROUND(volume_mn, 2) AS volume_mn,
       ROUND(value_cr, 2) AS value_cr,
       ROUND(volume_mn / n_days, 4) AS avg_daily_volume_mn,
       ROUND(value_cr / n_days, 2) AS avg_daily_value_cr,
       ROUND(value_cr / volume_mn * 10, 2) AS avg_ticket_rs,
       ROUND(100.0 * ((volume_mn / n_days) / LAG(volume_mn / n_days, 1) OVER (ORDER BY ym) - 1), 2) AS mom_avg_daily_volume_pct,
       ROUND(100.0 * ((volume_mn / n_days) / LAG(volume_mn / n_days, 12) OVER (ORDER BY ym) - 1), 2) AS yoy_avg_daily_volume_pct,
       ROUND(100.0 * ((value_cr / n_days) / LAG(value_cr / n_days, 12) OVER (ORDER BY ym) - 1), 2) AS yoy_avg_daily_value_pct,
       ROUND(100.0 * ((value_cr / volume_mn) / LAG(value_cr / volume_mn, 12) OVER (ORDER BY ym) - 1), 2) AS yoy_avg_ticket_pct
FROM m
