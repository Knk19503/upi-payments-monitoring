
-- Check 1: NPCI's Total row in each daily file versus the sum of that file's daily rows.
-- Tolerance: every daily figure is rounded to 2 decimals, so n rows plus the total can be off by at most 0.005 * (n + 1).
CREATE OR REPLACE TABLE recon_file_totals AS
SELECT t.source_file,
       t.ym,
       d.n_days,
       t.file_total_volume_mn,
       ROUND(d.sum_volume_mn, 2) AS sum_volume_mn,
       ROUND(t.file_total_volume_mn - d.sum_volume_mn, 2) AS diff_volume_mn,
       t.file_total_value_cr,
       ROUND(d.sum_value_cr, 2) AS sum_value_cr,
       ROUND(t.file_total_value_cr - d.sum_value_cr, 2) AS diff_value_cr,
       ROUND(0.005 * (d.n_days + 1), 3) AS tolerance,
       CASE WHEN t.file_total_volume_mn IS NULL OR t.file_total_value_cr IS NULL OR d.n_days IS NULL THEN 'MISSING VALUE'
            WHEN ABS(t.file_total_volume_mn - d.sum_volume_mn) <= 0.005 * (d.n_days + 1)
             AND ABS(t.file_total_value_cr - d.sum_value_cr) <= 0.005 * (d.n_days + 1) THEN 'ok'
            ELSE 'MISMATCH' END AS status
FROM daily_file_totals t
LEFT JOIN (SELECT source_file, COUNT(*) AS n_days, SUM(volume_mn) AS sum_volume_mn, SUM(value_cr) AS sum_value_cr
           FROM daily_clean GROUP BY source_file) d
       ON d.source_file = t.source_file;

-- Check 2: sum of daily rows versus NPCI's separate monthly table. LEFT JOIN keeps months that have no monthly row, and labels them.
CREATE OR REPLACE TABLE recon_daily_vs_monthly AS
SELECT d.ym,
       d.n_days,
       d.is_partial_month,
       ROUND(d.sum_volume_mn, 2) AS daily_sum_volume_mn,
       m.volume_mn AS npci_monthly_volume_mn,
       ROUND(d.sum_volume_mn - m.volume_mn, 2) AS diff_volume_mn,
       ROUND(d.sum_value_cr, 2) AS daily_sum_value_cr,
       m.value_cr AS npci_monthly_value_cr,
       ROUND(d.sum_value_cr - m.value_cr, 2) AS diff_value_cr,
       ROUND(0.005 * (d.n_days + 1), 3) AS tolerance,
       CASE WHEN d.is_partial_month THEN 'partial month (excluded)'
            WHEN m.ym IS NULL THEN 'no NPCI monthly row'
            WHEN m.is_partial THEN 'partial month (excluded)'
            WHEN ABS(d.sum_volume_mn - m.volume_mn) <= 0.005 * (d.n_days + 1)
             AND ABS(d.sum_value_cr - m.value_cr) <= 0.005 * (d.n_days + 1) THEN 'ok'
            ELSE 'MISMATCH' END AS status
FROM (SELECT ym, COUNT(*) AS n_days, MAX(CASE WHEN is_partial_month THEN 1 ELSE 0 END) = 1 AS is_partial_month,
             SUM(volume_mn) AS sum_volume_mn, SUM(value_cr) AS sum_value_cr
      FROM daily_clean GROUP BY ym) d
LEFT JOIN monthly_clean m ON m.ym = d.ym
