# UPI Payments Monitoring: anomaly detection on public NPCI data (practice project)

A small monitoring system built on public NPCI UPI statistics. It flags unusual changes in daily volume, value and average ticket size, compares three detection methods on injected synthetic anomalies, and produces a simulated alert log and a Power BI dashboard.

> **Practice scenario (invented):** "A payments-operations team wants an early-warning system that flags unusual changes in UPI volume, value and average ticket size, and shows how well different detection methods work."
>
> The anomalies used for evaluation are synthetic and the alerts are simulated. Nothing was deployed or sent anywhere. The data is public aggregate data, so it supports no claims about individual users or banks.

## Key results

- **Data:** 730 days of NPCI daily UPI statistics (2024-11-01 to 2026-10-31), with no missing days, plus NPCI monthly statistics (58 rows).
- **Checks:** 24 of 24 daily files match NPCI's own Total row; all 22 months present in both tables match NPCI's monthly table (2 further months have no monthly row); 7 of 7 months and 5 of 5 quarters match NPCI's Retail Payments Statistics PDF. The largest volume difference was 0.06 Mn, which is rounding.
- **Growth and mix:** average daily volume rose from 516 Mn (2024-11) to 822 Mn (2026-10), while average ticket size moved from Rs 1,392 to Rs 1,238. In 2026-10, average daily volume was +23.0% on a year earlier (value +15.6%, average ticket -6.0%).
- **Weekly and monthly rhythm:** daily value is about 18% below its weekly average on Sundays, while volume stays within 0.7% of it on every weekday. Value runs +20.5% and +22.4% against its monthly average on the 1st and 2nd, and -8.8% on the 25th.
- **Why levels are not used:** a raw-level IQR learned on the first 180 days flagged 397 of 730 days on this growing series, so every detector works on residuals from a calendar-aware baseline.
- **Detector comparison (injected anomalies only):** at default thresholds RobustZ had the highest F1 (0.667) and IsolationForest the lowest (0.316).
- **Real data, unmodified:** 21 of 514 monitored days were flagged by at least one method and 6 by all three. 12 of the 21 alert days fall on or next to a listed holiday or festival, which is a hypothesis, not a cause. 9 remain unexplained.

## Detector comparison

240 synthetic events (30 replicates, seed 42) were injected into a copy of the real series: spikes, drops, level shifts and ticket-size shifts. Each method then ran on the modified series.

| Method | Default threshold | Precision | Event recall | F1 | False-alarm days / flagged days |
|---|---|---|---|---|---|
| Robust z-score | 5 | 0.633 | 0.704 | 0.667 | 275 of 750 |
| IQR fences | 3 | 0.579 | 0.717 | 0.641 | 365 of 868 |
| Isolation Forest | 0.98 | 0.301 | 0.333 | 0.316 | 218 of 312 |

Precision counts flags inside event windows; flags on genuinely unusual real days count as false alarms, so precision is conservative. Event recall is detected events divided by injected events. Small level shifts and small ticket shifts were the hardest to detect (event recall 0.03 to 0.37 across methods). Default thresholds were fixed before the simulation, using the alarm rate on the clean real series. Results depend on my event design and say nothing about real incidents.

## Alert simulation

21 alert days in 514 monitored days (1.23 per 30 days), with at most 4 in any month and no alerts in 6 of 17 months. Severity is the number of methods that agree (3 High, 2 Medium, 1 Low), which is a convention and not a calibrated risk score.

## Method in short

1. **Clean and reconcile** every file with a logged rule (`docs/cleaning_rules.md`).
2. **Expected value:** for each day, a regression fitted on the previous 120 days only (trend, weekday, day-of-month pattern) predicts each metric.
3. **Score the gap** (log observed / expected) with three detectors: IQR fences and a robust z-score on the previous 60 days of residuals, and an Isolation Forest trained on the previous 90 days and refitted every 30 days.
4. **Evaluate** on injected anomalies and report precision, recall, F1, detection delay and threshold sensitivity.
5. **Alert log** with severity and rule-based reason codes, a monthly backtest and a sample message.

## Data

| Source | Used for |
|---|---|
| NPCI UPI Daily Product Statistics (npci.org.in/statistics) | the main series |
| NPCI UPI Monthly Product Statistics | multi-year growth and a cross-check |
| NPCI Retail Payments Statistics (PDF) | cross-check of monthly and quarterly totals |
| NPCI UPI downtime table (one month) | context only: it has no dates, so it could not validate any date |

Files were downloaded manually from the NPCI website. **NPCI's reuse and licence terms were not verified, so the raw files are not included in this repository.** To reproduce, download the files yourself (see below). Monthly files are missing April and May for each year to 2025-26 (10 months), and 2026-11 (24 of 30 days) is partial and excluded.

## Reproduce

1. Install Python with pandas, scikit-learn, DuckDB, openpyxl and JupyterLab (an Anaconda install plus `pip install duckdb` is enough). Tested with: pandas 2.2.3, numpy 2.1.3, scikit-learn 1.6.1, DuckDB 2.0.1.
2. Download the NPCI files into `data/raw/daily`, `data/raw/monthly` and `data/raw/downtime` (original NPCI file names, `.xlsx`).
3. Edit the `PROJECT` path in the first cell of each notebook.
4. Run the notebooks in order: `01_load`, `02_clean_reconcile`, `03_eda`, `04_detectors`, `05_real_flags`, `06_simulation`, `07_alerts`, `08_exports`, `09_documents`. Shut down each notebook's kernel before opening the next (DuckDB allows one open connection).

## Repository layout

| Path | What |
|---|---|
| `notebooks/` | the nine notebooks above |
| `src/monitor_lib.py` | baseline, detectors and simulation code |
| `sql/` | reconciliation and EDA SQL |
| `docs/` | cleaning rules and data dictionary (generated) |
| `reports/` | memo and figures |
| `dashboard/` | dashboard PDF and Power BI theme |

## Limitations

- Aggregate public data only: no user-behaviour, bank-level or daily success-rate analysis.
- Holiday matches come from news and government holiday lists, are hypotheses, and are not RBI-verified.
- The detectors use no holiday calendar, so many flagged days are probably known events.
- Isolation Forest was trained on only 90 days; its low scores here do not mean it is a weak method in general.
- Detection metrics describe injected anomalies only.
