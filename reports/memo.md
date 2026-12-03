# UPI payments monitoring: findings and limits

*Practice project, 2026-12-03. Public NPCI aggregate data. Alerts are simulated and were not deployed.*

## Purpose

A payments-operations team (an invented scenario) wants an early warning when UPI volume, value or average ticket size behaves unusually, and wants to know how well different detection methods work. This memo reports what the public data shows, how three detection methods compared on injected anomalies, and what the results do not show.

## Data and checks

The main series is NPCI's daily UPI statistics: 730 days from 2024-11-01 to 2026-10-31, with no gaps. The checks were: 24 of 24 daily files match NPCI's own monthly Total row; all 22 months present in both tables match NPCI's monthly table (two further months have no monthly row because April and May 2025 are missing from the downloaded monthly files); and 7 of 7 months and 5 of 5 quarters match NPCI's Retail Payments Statistics PDF. The largest volume difference was 0.06 Mn, consistent with NPCI rounding each daily figure to two decimals. No daily row was deleted or edited; the full rule list is in `docs/cleaning_rules.md`.

## What the data shows

- **Growth.** Average daily volume rose from 516 Mn (2024-11) to 822 Mn (2026-10), while average ticket size moved from Rs 1,392 to Rs 1,238. In 2026-10, average daily volume was +23.0% on a year earlier (average daily value +15.6%, average ticket -6.0%). Over the last 12 months, year-on-year growth in average daily volume stayed between 21.5% and 32.2%. The fall in average ticket size is an association in aggregate data; it says nothing about why or about individual users.
- **Rhythm.** Daily value is about 18% below its weekly average on Sundays, while volume varies by under 1% across weekdays. Value is +20.5% and +22.4% against its monthly average on the 1st and 2nd and -8.8% on the 25th. This rhythm is why the baseline includes weekday and day-of-month terms.
- **Why not raw levels.** A raw-level IQR learned on the first 180 days flagged 397 of 730 days, because the series grows. All detectors therefore score residuals from a baseline fitted on the previous 120 days (trend, weekday, day-of-month pattern).

## Detector comparison on injected anomalies

240 synthetic events (spikes, drops, level shifts, ticket-size shifts) were injected into the real series in 30 replicates with a fixed seed (42).

| Method | Default threshold | Precision | Event recall | F1 | False-alarm days / flagged days |
|---|---|---|---|---|---|
| Robust z-score | 5 | 0.633 | 0.704 | 0.667 | 275 of 750 |
| IQR fences | 3 | 0.579 | 0.717 | 0.641 | 365 of 868 |
| Isolation Forest | 0.98 | 0.301 | 0.333 | 0.316 | 218 of 312 |

RobustZ scored best at the default thresholds and IsolationForest lowest. Raising a threshold raised precision and lowered recall for every method. Small level shifts and small ticket shifts were the hardest to detect (event recall 0.03 to 0.37); large one-day spikes and drops were caught most reliably by IQR and RobustZ (event recall 0.97 to 1.00). Default thresholds were set beforehand from the alarm rate on the clean real series, not tuned on these results; the best F1 per method after the fact would be IQR 0.681 (threshold 4), RobustZ 0.675 (threshold 6), IsolationForest 0.367 (threshold 0.9), which is optimistic. Isolation Forest was trained on only 90 days, so its result should not be read as a verdict on the method.

## Real data and simulated alerts

On the unmodified series, 21 of 514 monitored days were flagged by at least one method and 6 by all three. As a simulated alert log this is 21 alert days (6 High, 8 Medium, 7 Low), 1.23 per 30 days, with no alerts in 6 of 17 months. 12 of the alert days fall on or next to a listed holiday or festival and 9 are unexplained; the holiday matches are hypotheses taken from news and government holiday lists, not confirmed causes.

## Limits

- The evaluation uses injected anomalies, so the metrics describe my synthetic design, not real incidents.
- The detectors use no holiday calendar; many flagged days are probably known events.
- Data is aggregate. There is no bank-level, user-level or daily success-rate information, and the one downtime table (one month, no dates) could not validate any date.
- NPCI's reuse terms were not verified, so the raw data is not published.

## Next steps

Add an RBI-verified holiday calendar as a baseline feature and re-run the comparison. Obtain a longer daily history so yearly seasonality can be estimated. Compare detectors on real labelled incidents if a verified incident log becomes available.
