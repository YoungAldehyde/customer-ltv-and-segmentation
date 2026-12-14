# Study design

The public run uses both worksheets of [UCI Online Retail II](https://doi.org/10.24432/C5CG6D). Exclude the last observed day, cancellations, nonpositive quantities and prices, exact duplicates and missing customer or invoice identifiers. Aggregate gross spend by customer and purchase day. Returns, acquisition costs and profit are outside the target.

At each cutoff, forecast 90 days for every existing customer. Zero future purchases stay in the denominator. Fit the boosting model at the preceding cutoff with labels that end before the forecast. The repeat-purchase model fits the full available history through the forecast cutoff. The two years have different history lengths.

For an undefined Gamma-Gamma population mean, single-purchase customers use the median prior repeat spend. For an unstable purchase expectation the forecast uses numerical integration. Each report gives fallback counts. The synthetic case shares assumptions with the probabilistic model and is useful for testing the pipeline.
