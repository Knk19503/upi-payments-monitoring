# Data dictionary

Generated on 2026-12-03 from the DuckDB database. Units: volume in millions (Mn), value in crore rupees (Cr), average ticket in rupees. Tables marked SIMULATED hold results from injected synthetic anomalies and must never be read as real incidents.

## `daily_clean`

real series. 730 rows.

| Column | Type | Description |
|---|---|---|
| `date` | DATE | Calendar date (daily data). |
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `dow` | INTEGER | Day of week, 0 = Monday. |
| `dow_name` | VARCHAR | Day of week name. |
| `is_month_end` | BOOLEAN | True on the last calendar day of the month. |
| `days_in_month` | INTEGER | Calendar days in that month. |
| `is_partial_month` | BOOLEAN | True if the daily data holds fewer days than the month has. |
| `volume_mn` | DOUBLE | UPI transaction volume in millions (Mn). |
| `value_cr` | DOUBLE | UPI transaction value in crore rupees (1 Cr = 10^7 rupees). |
| `avg_ticket_rs` | DOUBLE | Average ticket size in rupees = value_cr / volume_mn * 10. |
| `source_file` | VARCHAR | Name of the NPCI file the row came from. |

## `monthly_clean`

real series. 58 rows.

| Column | Type | Description |
|---|---|---|
| `month_start` | DATE | First day of the month (monthly table). |
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `fy` | VARCHAR | Financial year label, e.g. FY2026-27. |
| `days_in_month` | INTEGER | Calendar days in that month. |
| `implied_days` | DOUBLE | volume / average daily volume = number of days NPCI counted in the month. |
| `is_partial` | BOOLEAN | True if implied_days is below days in month. |
| `volume_mn` | DOUBLE | UPI transaction volume in millions (Mn). |
| `avg_daily_volume_mn` | DOUBLE | Volume divided by days counted, in Mn per day. |
| `value_cr` | DOUBLE | UPI transaction value in crore rupees (1 Cr = 10^7 rupees). |
| `avg_daily_value_cr` | DOUBLE | Value divided by days counted, in Cr per day. |
| `avg_ticket_rs` | DOUBLE | Average ticket size in rupees = value_cr / volume_mn * 10. |
| `source_file` | VARCHAR | Name of the NPCI file the row came from. |

## `downtime_clean`

real series. 11 rows.

| Column | Type | Description |
|---|---|---|
| `period_ym` | VARCHAR | Month the downtime file covers. |
| `bank` | VARCHAR | Member bank name. |
| `incident_count` | BIGINT | Number of downtime incidents reported for the bank. |
| `downtime_hhmm` | VARCHAR | Total downtime as HH:MM text. |
| `downtime_minutes` | DOUBLE | Total downtime in minutes. |
| `source_file` | VARCHAR | Name of the NPCI file the row came from. |

## `eda_monthly_from_daily`

real series. 24 rows.

| Column | Type | Description |
|---|---|---|
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `n_days` | BIGINT | Number of days in the group. |
| `volume_mn` | DOUBLE | UPI transaction volume in millions (Mn). |
| `value_cr` | DOUBLE | UPI transaction value in crore rupees (1 Cr = 10^7 rupees). |
| `avg_daily_volume_mn` | DOUBLE | Volume divided by days counted, in Mn per day. |
| `avg_daily_value_cr` | DOUBLE | Value divided by days counted, in Cr per day. |
| `avg_ticket_rs` | DOUBLE | Average ticket size in rupees = value_cr / volume_mn * 10. |
| `mom_avg_daily_volume_pct` | DOUBLE | Month-on-month change in average daily volume, percent. |
| `yoy_avg_daily_volume_pct` | DOUBLE | Year-on-year change in average daily volume, percent. |
| `yoy_avg_daily_value_pct` | DOUBLE | Year-on-year change in average daily value, percent. |
| `yoy_avg_ticket_pct` | DOUBLE | Year-on-year change in average ticket size, percent. |

## `eda_monthly_npci`

real series. 57 rows.

| Column | Type | Description |
|---|---|---|
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `fy` | VARCHAR | Financial year label, e.g. FY2026-27. |
| `volume_mn` | DOUBLE | UPI transaction volume in millions (Mn). |
| `avg_daily_volume_mn` | DOUBLE | Volume divided by days counted, in Mn per day. |
| `value_cr` | DOUBLE | UPI transaction value in crore rupees (1 Cr = 10^7 rupees). |
| `avg_daily_value_cr` | DOUBLE | Value divided by days counted, in Cr per day. |
| `avg_ticket_rs` | DOUBLE | Average ticket size in rupees = value_cr / volume_mn * 10. |
| `yoy_avg_daily_volume_pct` | DOUBLE | Year-on-year change in average daily volume, percent. |
| `yoy_avg_daily_value_pct` | DOUBLE | Year-on-year change in average daily value, percent. |
| `yoy_avg_ticket_pct` | DOUBLE | Year-on-year change in average ticket size, percent. |

## `eda_jun_oct_by_fy`

real series. 6 rows.

| Column | Type | Description |
|---|---|---|
| `fy` | VARCHAR | Financial year label, e.g. FY2026-27. |
| `months` | BIGINT | Number of months included. |
| `volume_mn` | DOUBLE | UPI transaction volume in millions (Mn). |
| `value_cr` | DOUBLE | UPI transaction value in crore rupees (1 Cr = 10^7 rupees). |
| `avg_ticket_rs` | DOUBLE | Average ticket size in rupees = value_cr / volume_mn * 10. |
| `volume_growth_vs_prev_fy_pct` | DOUBLE | Growth in volume versus the previous financial year, same months, percent. |
| `value_growth_vs_prev_fy_pct` | DOUBLE | Growth in value versus the previous financial year, same months, percent. |

## `eda_dow_profile`

real series. 21 rows.

| Column | Type | Description |
|---|---|---|
| `metric` | VARCHAR | volume_mn, value_cr or ticket_rs. |
| `dow` | BIGINT | Day of week, 0 = Monday. |
| `dow_name` | VARCHAR | Day of week name. |
| `ratio_to_7day_mean` | DOUBLE | Day's value divided by the centred 7-day mean (1.00 = average). |
| `n_days` | BIGINT | Number of days in the group. |

## `eda_dom_profile`

real series. 93 rows.

| Column | Type | Description |
|---|---|---|
| `metric` | VARCHAR | volume_mn, value_cr or ticket_rs. |
| `day_of_month` | BIGINT | Day number within the month (1 to 31). |
| `pct_vs_31day_mean` | DOUBLE | Percent difference from the centred 31-day mean, averaged over days. |
| `n_days` | BIGINT | Number of days in the group. |

## `det_daily`

real series. 1542 rows.

| Column | Type | Description |
|---|---|---|
| `date` | DATE | Calendar date (daily data). |
| `metric` | VARCHAR | volume_mn, value_cr or ticket_rs. |
| `observed` | DOUBLE | Observed value on the day (unit depends on metric). |
| `expected` | DOUBLE | Expected value from the calendar-aware baseline. |
| `residual_log` | DOUBLE | log(observed / expected). 0.05 means about 5% above expected. |
| `iqr_score` | DOUBLE | Distance beyond the IQR fences in IQR units (flag if above threshold). |
| `z_score` | DOUBLE | Robust z-score of the residual (flag if absolute value above threshold). |

## `det_if`

real series. 514 rows.

| Column | Type | Description |
|---|---|---|
| `date` | DATE | Calendar date (daily data). |
| `if_percentile` | DOUBLE | Isolation Forest score as a percentile of its training window. |

## `real_flags_day`

real series. 514 rows.

| Column | Type | Description |
|---|---|---|
| `date` | DATE | Calendar date (daily data). |
| `iqr_flag` | BIGINT | 1 if the IQR method flagged the day on any metric. |
| `z_flag` | BIGINT | 1 if the robust z method flagged the day on any metric. |
| `if_flag` | BIGINT | 1 if Isolation Forest flagged the day. |
| `n_methods` | BIGINT | Number of methods (0 to 3) that flagged the day. |
| `volume_dev_pct` | DOUBLE | Volume deviation from expected, percent. |
| `value_dev_pct` | DOUBLE | Value deviation from expected, percent. |
| `ticket_dev_pct` | DOUBLE | Average ticket deviation from expected, percent. |
| `weekday` | VARCHAR | Weekday name. |
| `data_source` | VARCHAR | Which series the row comes from. |

## `real_date_notes`

real series. 21 rows.

| Column | Type | Description |
|---|---|---|
| `date` | VARCHAR | Calendar date (daily data). |
| `explanation_status` | VARCHAR | unexplained or hypothesis. Never 'verified' unless a source shows the cause. |
| `explanation` | VARCHAR | Hypothesis text, if any. |
| `source` | VARCHAR | URL of the source that confirms the calendar fact in the explanation. |

## `alert_log`

simulated alerts on the real series. 21 rows.

| Column | Type | Description |
|---|---|---|
| `alert_id` | BIGINT | Alert number. |
| `alert_date` | DATE | Date the simulated alert refers to. |
| `primary_metric` | VARCHAR | Metric with the largest absolute z-score that day. |
| `observed` | DOUBLE | Observed value on the day (unit depends on metric). |
| `expected` | DOUBLE | Expected value from the calendar-aware baseline. |
| `deviation_pct` | DOUBLE | Deviation of the primary metric from expected, percent. |
| `volume_dev_pct` | DOUBLE | Volume deviation from expected, percent. |
| `value_dev_pct` | DOUBLE | Value deviation from expected, percent. |
| `ticket_dev_pct` | DOUBLE | Average ticket deviation from expected, percent. |
| `methods_agreeing` | BIGINT | Number of methods that flagged the day. |
| `methods` | VARCHAR | Names of the methods that flagged the day. |
| `severity` | VARCHAR | High (3 methods), Medium (2), Low (1). A convention, not a calibrated risk score. |
| `reason_code` | VARCHAR | Rule-based code from volume and ticket z-scores. |
| `explanation_status` | VARCHAR | unexplained or hypothesis. Never 'verified' unless a source shows the cause. |
| `explanation` | VARCHAR | Hypothesis text, if any. |
| `explanation_source` | VARCHAR | Same as source, copied into the alert log. |
| `data_source` | VARCHAR | Which series the row comes from. |
| `alert_type` | VARCHAR | States that the alert is simulated. |

## `alert_backtest_monthly`

simulated alerts on the real series. 17 rows.

| Column | Type | Description |
|---|---|---|
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `days_monitored` | BIGINT | Days in the monitoring window for the month. |
| `alert_days` | BIGINT | Days flagged by at least one method. |
| `high` | BIGINT | Alert days with severity High. |
| `medium` | BIGINT | Alert days with severity Medium. |
| `low` | BIGINT | Alert days with severity Low. |
| `alert_days_per_30d` | DOUBLE | Alert days scaled to 30 days. |

## `alert_sample_message`

simulated alerts on the real series. 1 rows.

| Column | Type | Description |
|---|---|---|
| `alert_id` | BIGINT | Alert number. |
| `message` | VARCHAR | Sample alert text. |

## `sim_events`

SIMULATED. 240 rows.

| Column | Type | Description |
|---|---|---|
| `rep` | BIGINT | Simulation replicate number (0 to 29). |
| `type` | VARCHAR | Injected event type: spike, drop, level_shift or ticket_shift. |
| `size` | VARCHAR | small or large. |
| `magnitude_pct` | DOUBLE | Size of the injected change, percent. |
| `start_date` | DATE | First day of the injected event. |
| `end_date` | DATE | Last day of the injected event. |
| `n_days` | BIGINT | Number of days in the group. |

## `sim_event_results`

SIMULATED. 720 rows.

| Column | Type | Description |
|---|---|---|
| `rep` | BIGINT | Simulation replicate number (0 to 29). |
| `method` | VARCHAR | Detection method: IQR, RobustZ or IsolationForest. |
| `threshold` | DOUBLE | Threshold used by the method. |
| `type` | VARCHAR | Injected event type: spike, drop, level_shift or ticket_shift. |
| `size` | VARCHAR | small or large. |
| `detected` | BOOLEAN | True if at least one flagged day fell inside the event window. |
| `delay_days` | BIGINT | First flagged day minus event start, detected events only. |
| `days_flagged` | BIGINT | Flagged days inside the event window. |
| `event_days` | BIGINT | Length of the event in days. |

## `sim_by_method`

SIMULATED. 3 rows.

| Column | Type | Description |
|---|---|---|
| `method` | VARCHAR | Detection method: IQR, RobustZ or IsolationForest. |
| `threshold` | DOUBLE | Threshold used by the method. |
| `events` | BIGINT | Number of injected events. |
| `events_detected` | BIGINT | Events with at least one flagged day. |
| `flagged_days` | BIGINT | Days flagged. |
| `false_alarm_days` | BIGINT | Flagged days outside event windows. |
| `precision` | DOUBLE | Flagged days inside event windows / all flagged days. |
| `event_recall` | DOUBLE | Detected events / injected events. |
| `f1` | DOUBLE | Harmonic mean of precision and event_recall. |
| `mean_delay_days` | DOUBLE | Mean detection delay, days. |
| `median_delay_days` | DOUBLE | Median detection delay, days. |

## `sim_sensitivity`

SIMULATED. 18 rows.

| Column | Type | Description |
|---|---|---|
| `method` | VARCHAR | Detection method: IQR, RobustZ or IsolationForest. |
| `threshold` | DOUBLE | Threshold used by the method. |
| `is_default` | BOOLEAN | True for the default threshold. |
| `flagged_days` | BIGINT | Days flagged. |
| `false_alarm_days` | BIGINT | Flagged days outside event windows. |
| `precision` | DOUBLE | Flagged days inside event windows / all flagged days. |
| `event_recall` | DOUBLE | Detected events / injected events. |
| `f1` | DOUBLE | Harmonic mean of precision and event_recall. |
| `real_flagged_per_100_days` | DOUBLE | Flags per 100 days on the clean real series. |
| `sim_false_alarm_days_per_100` | DOUBLE | False-alarm days per 100 simulated days. |

## `sim_by_type`

SIMULATED. 24 rows.

| Column | Type | Description |
|---|---|---|
| `method` | VARCHAR | Detection method: IQR, RobustZ or IsolationForest. |
| `type` | VARCHAR | Injected event type: spike, drop, level_shift or ticket_shift. |
| `size` | VARCHAR | small or large. |
| `events` | BIGINT | Number of injected events. |
| `detected` | BIGINT | True if at least one flagged day fell inside the event window. |
| `event_recall` | DOUBLE | Detected events / injected events. |
| `mean_delay_days` | DOUBLE | Mean detection delay, days. |

## `cleaning_log`

reference. 17 rows.

| Column | Type | Description |
|---|---|---|
| `step_no` | INTEGER | Order of the step. |
| `step` | VARCHAR | Name of the step. |
| `rule` | VARCHAR | Rule applied. |
| `rows_before` | BIGINT | Rows or items examined. |
| `rows_after` | BIGINT | Rows or items passing. |
| `notes` | VARCHAR | Counts and details found. |

## `recon_file_totals`

reference. 24 rows.

| Column | Type | Description |
|---|---|---|
| `source_file` | VARCHAR | Name of the NPCI file the row came from. |
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `n_days` | BIGINT | Number of days in the group. |
| `file_total_volume_mn` | DOUBLE | NPCI's Total row volume in the file. |
| `sum_volume_mn` | DOUBLE | Sum of the daily volumes in the file. |
| `diff_volume_mn` | DOUBLE | Difference in volume (Mn). |
| `file_total_value_cr` | DOUBLE | NPCI's Total row value in the file. |
| `sum_value_cr` | DOUBLE | Sum of the daily values in the file. |
| `diff_value_cr` | DOUBLE | Difference in value (Cr). |
| `tolerance` | DECIMAL(23,3) | Allowed absolute difference. |
| `status` | VARCHAR | ok, MISMATCH or a label explaining why the month was not compared. |

## `recon_daily_vs_monthly`

reference. 24 rows.

| Column | Type | Description |
|---|---|---|
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `n_days` | BIGINT | Number of days in the group. |
| `is_partial_month` | BOOLEAN | True if the daily data holds fewer days than the month has. |
| `daily_sum_volume_mn` | DOUBLE | Sum of daily volumes. |
| `npci_monthly_volume_mn` | DOUBLE | Volume in NPCI's monthly table. |
| `diff_volume_mn` | DOUBLE | Difference in volume (Mn). |
| `daily_sum_value_cr` | DOUBLE | Sum of daily values. |
| `npci_monthly_value_cr` | DOUBLE | Value in NPCI's monthly table. |
| `diff_value_cr` | DOUBLE | Difference in value (Cr). |
| `tolerance` | DECIMAL(23,3) | Allowed absolute difference. |
| `status` | VARCHAR | ok, MISMATCH or a label explaining why the month was not compared. |

## `recon_pdf_check`

reference. 7 rows.

| Column | Type | Description |
|---|---|---|
| `ym` | VARCHAR | Month as text YYYY-MM. |
| `pdf_volume_mn` | DOUBLE | Volume in the NPCI Retail Payments Statistics PDF (Mn). |
| `npci_monthly_volume_mn` | DOUBLE | Volume in NPCI's monthly table. |
| `diff_volume_mn` | DOUBLE | Difference in volume (Mn). |
| `pdf_value_bn` | DOUBLE | Value in the PDF (Bn, 1 Bn = 100 Cr). |
| `npci_monthly_value_bn` | DOUBLE | Value in NPCI's monthly table in Bn. |
| `diff_value_bn` | DOUBLE | Difference in value (Bn). |
| `status` | VARCHAR | ok, MISMATCH or a label explaining why the month was not compared. |

## `recon_pdf_quarterly`

reference. 5 rows.

| Column | Type | Description |
|---|---|---|
| `quarter` | VARCHAR | Quarter label. |
| `n_days` | BIGINT | Number of days in the group. |
| `pdf_volume_mn` | DOUBLE | Volume in the NPCI Retail Payments Statistics PDF (Mn). |
| `daily_sum_volume_mn` | DOUBLE | Sum of daily volumes. |
| `diff_volume_mn` | DOUBLE | Difference in volume (Mn). |
| `pdf_value_bn` | DOUBLE | Value in the PDF (Bn, 1 Bn = 100 Cr). |
| `daily_sum_value_bn` | DOUBLE | Sum of daily values in Bn. |
| `diff_value_bn` | DOUBLE | Difference in value (Bn). |
| `status` | VARCHAR | ok, MISMATCH or a label explaining why the month was not compared. |
