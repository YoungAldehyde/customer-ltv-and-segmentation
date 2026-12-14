# Which purchases count?

Combine both UCI sheets. Remove exact duplicate lines, unidentifiable customers, missing invoice IDs or dates, credit invoices beginning with C, nonpositive prices and nonpositive quantities. Identical legitimate rows can be lost. Unlinked refunds cannot be reconciled reliably here, so the target is positive gross spend. Exclude the final partial date.

Collapse lines and multiple checkouts to a purchase day. BG/NBD frequency counts days after the first, recency spans first to last and age runs from first to the exclusive cutoff. Gamma-Gamma learns from positive repeat spend. For one-time buyers it uses the population expectation. Check the dependence between order size and cadence before trusting that assumption.

The boosted model trains on the preceding 90-day horizon using an even earlier history. Freeze a later customer roster and score all methods on the same next 90 days. Keep customers who spend zero. New customers during evaluation are outside the forecast. A single historical split leaves seasonality and mix shifts unresolved.

## When the population mean is undefined

The public workbook exposed a boundary fit. With the Gamma-Gamma shape parameter q at 1, the library's population mean divides by zero. For a customer with x repeat days and average repeat spend m, evaluate the equivalent conditional mean directly as p(v + xm) / (px + q − 1). This remains defined when x is positive. For one-time buyers at q ≤ 1.000001, use the median of customer-level repeat spend in the calibration period and report how many estimates required that fallback. No holdout outcomes inform this choice. Treat this hybrid forecast as a sensitivity case. The validation still rejects invalid forecasts.

## High-frequency purchases

After correcting the spend estimate the public run still flagged invalid forecasts. For nonfinite or negative closed-form BG/NBD counts, integrate the same model's conditional mean over the posterior dropout probability. For a living customer with x repeats, use Beta(a, b + x) weights and the Gamma(r + x, alpha + age) posterior for the purchase rate. Gauss–Jacobi quadrature integrates the expected number before dropout, weighted by the probability of being alive. The toy test uses a case with exact integral log(2). Count each use in the report and stop on any remaining invalid result.
