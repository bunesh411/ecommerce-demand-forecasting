# E-Commerce Demand Forecasting Platform

A production-style machine-learning project that forecasts daily order demand for a selected country or for all countries combined. It uses the public [UCI Online Retail dataset](https://archive.ics.uci.edu/ml/datasets/Online%2BRetail), compares several models with a time-based holdout, exposes predictions through a Flask API, records operational metrics, and packages the service with Docker.

## Results

The source contains 541,909 transactions from 1 December 2010 through 9 December 2011 across 38 countries. After removing cancellations, invalid quantities/prices, and duplicates, 524,878 transactions remain.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Random Forest | **450.90** | **2,420.62** | **0.8400** |
| Gradient Boosting | 464.91 | 2,465.54 | 0.8340 |
| Ridge Regression | 469.92 | 2,511.58 | 0.8278 |
| Seven-day baseline | 499.16 | 2,749.64 | 0.7936 |

Random Forest was selected because it achieved the lowest MAE on the final 60-day holdout period.

![Model comparison](reports/figures/model_comparison.png)

## Project structure

```text
├── app.py                         Flask prediction API
├── data/processed/                Automated ingestion output
├── models/                        Trained model and evaluation results
├── notebooks/eda.py               Reproducible EDA
├── reports/figures/               EDA and model charts
├── src/data_ingestion.py          Loading, cleaning, and aggregation
├── src/model.py                   Features, training, comparison, forecasting
├── src/logging_config.py          Configurable application logging
├── src/monitoring.py              Prediction/error/latency monitoring
├── tests/                          API, model, ingestion, and logging tests
├── run_tests.py                   Single test command
├── Dockerfile                     Container definition
└── docker-compose.yml             Optional local container runner
```

## Run locally

These commands work in PowerShell or a terminal opened in the project folder.

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Download `Online Retail.xlsx` from the [UCI repository](https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx) and place it in `data/raw/`. The raw workbook is intentionally excluded from Git because the repository already contains the processed daily dataset needed to run the API.

Rebuild every data/model artifact if desired:

```bash
python -m src.data_ingestion --input "data/raw/Online Retail.xlsx" --output data/processed/daily_demand.csv
python -m notebooks.eda --input "data/raw/Online Retail.xlsx" --output reports/figures
python -m src.model --data data/processed/daily_demand.csv --artifacts models --test-days 60
python scripts_plot_models.py
```

## Run all unit tests

```bash
python run_tests.py
```

The tests use temporary models, log files, metric files, and transaction data. They do not overwrite the production model or production logs.

## Run the API

```bash
python app.py
```

Endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service and model health |
| GET | `/countries` | Valid prediction scopes |
| POST | `/predict` | Country or combined demand forecast |
| GET | `/metrics` | Model and operational performance |

Specific-country request:

```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"country\":\"France\",\"horizon\":7}"
```

All-country request:

```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"country\":\"all\",\"horizon\":7}"
```

`horizon` may be from 1 through 90 days. Country matching is case-insensitive.

## Run with Docker

```bash
docker build -t ecommerce-demand-api .
docker run --rm -p 5000:5000 ecommerce-demand-api
```

Then open `http://localhost:5000/health`.

## Monitoring

Each prediction records its country, horizon, and processing time in `logs/api.log`. `logs/metrics.json` tracks prediction count, error count, and average latency. `/metrics` also returns the saved holdout metrics for every candidate model. In a larger production system these measurements could be exported to Prometheus/Grafana and joined to later actual demand for drift and live error monitoring.

## Limitations

- The data covers only a little over one year, so the platform forecasts daily rather than monthly demand.
- The United Kingdom dominates total volume, so aggregate metrics can mask errors in smaller countries.
- External factors such as promotions, inventory, holidays, and pricing changes are not available.
- Predictions are planning estimates, not guaranteed future orders.

## Reproducibility

The random seed is fixed at 42. Training uses earlier dates and evaluates on the final 60 days, preventing future records from leaking into training. See [PROJECT_REPORT.md](PROJECT_REPORT.md) and [PEER_REVIEW_CHECKLIST.md](PEER_REVIEW_CHECKLIST.md) for more detail.

