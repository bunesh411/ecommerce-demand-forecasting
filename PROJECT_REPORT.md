# Project Report

## Business problem

An e-commerce operations team needs an estimate of upcoming ordered units to support inventory and fulfillment planning. The platform forecasts daily demand for a chosen country and for all countries combined.

## Data

The UCI Online Retail workbook contains 541,909 transaction lines, eight columns, 38 countries, and dates from 1 December 2010 through 9 December 2011. Cleaning removes cancelled invoices, non-positive quantity or price, invalid essential fields, and exact duplicates. Missing customer IDs are retained because customer identity is not needed for country-level demand.

The clean 524,878 transaction lines are aggregated into a complete daily series. Missing country-days are represented by zero demand. An additional `all` series sums daily demand across countries.

## Exploratory findings

- Demand varies substantially over time and rises strongly late in the year.
- The United Kingdom contributes most units and can dominate aggregate error.
- A small number of products account for a large share of ordered units.
- Demand changes by weekday, supporting the inclusion of calendar features.
- Cancellations and invalid negative quantities must be removed before modeling.

The supporting plots are in `reports/figures/`.

## Modeling

Features use only information that would exist before the predicted date:

- Demand lags of 1, 7, 14, and 28 days
- Seven- and 28-day rolling averages
- Seven-day rolling standard deviation
- Weekday, day of month, month, and weekend indicator
- Country encoded as a categorical feature

The baseline predicts the demand observed seven days earlier. Ridge Regression, Random Forest, and Gradient Boosting are compared on the same final 60-day holdout period. Random Forest achieved the lowest MAE and is saved as the production candidate.

## Production workflow

1. `data_ingestion.py` loads, validates, cleans, aggregates, and saves data.
2. `model.py` builds features, compares models, selects the candidate, and saves artifacts.
3. `app.py` loads the saved bundle and serves country or combined forecasts.
4. Logging and monitoring record requests, errors, model metrics, and latency.
5. Tests construct temporary inputs and models, avoiding production files.
6. Docker packages the complete API environment.

## Responsible use

Predictions should support human inventory planning rather than automatically authorizing purchases. Performance should be reviewed by country, especially for low-volume locations. The model should be retrained when recent actual demand becomes available or error/drift rises beyond an agreed operational threshold.

