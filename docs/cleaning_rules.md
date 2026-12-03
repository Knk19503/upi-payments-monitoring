# Cleaning and reconciliation rules

Generated on 2026-12-03 from the `cleaning_log` table in `data/processed/upi.duckdb` (notebook `02_clean_reconcile`). Every step wrote one row to the log.

**How to read the table.** For cleaning steps, `rows_before` and `rows_after` are the rows entering and leaving the step. For check steps (duplicates, completeness, reconciliations, partial months, coverage gaps), `rows_before` is the number of items examined or expected and `rows_after` is the number that passed. Only step 1 reduces the daily data: 24 NPCI `Total` rows were moved aside into their own table (`daily_file_totals`) for reconciliation.

**No daily row was deleted, imputed or edited.** Anything unexpected stops the notebook with an error instead of being dropped. The partial month in the monthly table (2026-11 (24 of 30 days)) is flagged and excluded from reconciliation and growth figures, not deleted. Months missing from the monthly files (10 of them) were not filled in.

**Tolerance.** NPCI rounds every daily figure to 2 decimals, so sums can differ slightly from NPCI's totals. A check passes when the absolute difference is at most 0.005 x (days + 1) for volume (Mn) and value (Cr). The largest volume difference found across all reconciliations was 0.06 Mn.

| Step | What | Rule | Rows before | Rows after | Notes |
|---|---|---|---|---|---|
| 1 | daily: separate file Total rows | rows whose Day = 'Total' are NPCI's own monthly sum, kept in daily_file_totals for reconciliation | 754 | 730 | 24 Total rows moved aside (one per file) |
| 2 | daily: parse dates | Day text -> date using month-name format | 730 | 730 | unparseable dates: 0 |
| 3 | daily: parse numbers | remove thousands commas, convert to number | 730 | 730 | non-numeric volume: 0, non-numeric value: 0 |
| 4 | daily: date inside file month | date's month must equal the month in the file name | 730 | 730 | mismatches: 0 |
| 5 | daily: duplicate dates | each date must appear once (none removed automatically) | 730 | 730 | duplicate dates: 0 |
| 6 | daily: calendar completeness | every calendar day between first and last date must exist | 730 | 730 | 2024-11-01 to 2026-10-31, missing days: 0 |
| 7 | daily: positive volume and value | volume > 0 and value > 0 (flag only) | 730 | 730 | non-positive rows: 0 |
| 8 | daily: derive avg ticket and calendar columns | avg_ticket_rs = value_cr / volume_mn * 10 | 730 | 730 | partial months in daily data: 0 rows |
| 9 | monthly: parse months and numbers | 'November-2026' -> date, text -> number | 58 | 58 | unparseable rows: 0 |
| 10 | monthly: duplicate months | each month must appear once | 58 | 58 | duplicates: 0 |
| 11 | monthly: flag partial months | implied days (volume / avg daily volume) < days in month -> is_partial, excluded from reconciliation and growth | 58 | 57 | partial: 2026-11 (24 of 30 days) |
| 12 | monthly: coverage gaps | months between Apr-2021 and the last month with no row (NOT filled in) | 68 | 58 | missing: 2021-04, 2021-05, 2022-04, 2022-05, 2023-04, 2023-05, 2024-04, 2024-05, 2025-04, 2025-05 |
| 13 | downtime: parse | HH:MM -> minutes, count -> number; file has bank and month only, no dates | 11 | 11 | banks: 11, incidents: 21, total downtime minutes: 1723 |
| 14 | reconcile: file Total vs sum of daily rows | \|diff\| <= 0.005*(n_days+1) for volume and value | 24 | 24 | max \|diff\| volume 0.03 Mn, value 0.0 Cr |
| 15 | reconcile: daily sums vs NPCI monthly table | complete months present in both tables, same tolerance | 22 | 22 | months without NPCI monthly row (left out): 2, partial months excluded: 0 |
| 16 | reconcile: PDF monthly UPI row vs NPCI monthly table | \|diff\| volume <= 0.05 Mn and value <= 0.01 Bn (PDF rounding) | 7 | 7 | months Apr-26 to Oct-26, max \|diff\| volume 0.02 Mn, value 0.0048 Bn |
| 17 | reconcile: PDF quarterly UPI columns vs sum of daily rows | \|diff\| volume <= 0.005*(days+1) Mn, value <= 0.005*(days+1)/100 + 0.005 Bn | 5 | 5 | quarters compared: 5, max \|diff\| volume 0.06 Mn, value 0.0048 Bn |

