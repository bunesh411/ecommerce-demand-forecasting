from __future__ import annotations

import os
import time

import joblib
from flask import Flask, jsonify, request

from src.logging_config import configure_logging
from src.model import forecast
from src.monitoring import PerformanceMonitor


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        MODEL_PATH=os.getenv("MODEL_PATH", "models/demand_forecaster.joblib"),
        LOG_PATH=os.getenv("LOG_PATH", "logs/api.log"),
        METRICS_PATH=os.getenv("METRICS_PATH", "logs/metrics.json"),
    )
    if config:
        app.config.update(config)

    bundle = app.config.get("MODEL_BUNDLE") or joblib.load(app.config["MODEL_PATH"])
    logger = configure_logging(app.config["LOG_PATH"])
    monitor = PerformanceMonitor(app.config["METRICS_PATH"])

    @app.get("/health")
    def health():
        return jsonify(
            status="healthy",
            model=bundle["model_name"],
            model_version=bundle["model_version"],
        )

    @app.get("/countries")
    def countries():
        return jsonify(countries=bundle["available_countries"])

    @app.post("/predict")
    def predict():
        started = time.perf_counter()
        payload = request.get_json(silent=True) or {}
        country = str(payload.get("country", "")).strip()
        try:
            horizon = int(payload.get("horizon", 7))
            if not country:
                raise ValueError("country is required; use 'all' for combined demand")
            predictions = forecast(bundle, country, horizon)
            latency = (time.perf_counter() - started) * 1000
            monitor.record_prediction(latency)
            logger.info("country=%s horizon=%s latency_ms=%.2f", country, horizon, latency)
            return jsonify(
                country=country,
                horizon=horizon,
                model=bundle["model_name"],
                model_version=bundle["model_version"],
                predictions=predictions,
            )
        except (TypeError, ValueError) as exc:
            monitor.record_error()
            logger.warning("prediction_error=%s", exc)
            return jsonify(error=str(exc)), 400

    @app.get("/metrics")
    def metrics():
        return jsonify(
            service=monitor.snapshot(),
            model=bundle["metrics"],
            trained_through=bundle["trained_through"],
        )

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)

