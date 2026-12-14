# Which purchases count?

Combine both UCI sheets. Remove exact duplicate lines, unidentifiable customers, missing invoice IDs or dates, credit invoices beginning with C, nonpositive prices and nonpositive quantities. Identical legitimate rows can be lost. Unlinked refunds cannot be reconciled reliably here, so the target is positive gross spend. Exclude the final partial date.

Collapse lines and multiple checkouts to a purchase day. BG/NBD frequency counts days after the first, recency spans first to last and age runs from first to the exclusive cutoff. Gamma-Gamma learns from positive repeat spend. For one-time buyers it uses the population expectation. Check the dependence between order size and cadence before trusting that assumption.

The boosted model trains on the preceding 90-day horizon using an even earlier history. Freeze a later customer roster and score all methods on the same next 90 days. Keep customers who spend zero. New customers during evaluation are outside the forecast. A single historical split leaves seasonality and mix shifts unresolved.
