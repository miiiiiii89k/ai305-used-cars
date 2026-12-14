"""Flask API: car price (regression) and transmission type (classification)."""
import logging

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

NUMERIC = ["Year", "Engine_Size", "Mileage"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("car-api")

price_model = joblib.load("models/regression.joblib")
gear_model = joblib.load("models/classification.joblib")
app = Flask(__name__)


def to_frame(model, payload):
    """One-row table with exactly the columns the model was trained on."""
    if not isinstance(payload, dict):
        raise ValueError("send a JSON object")
    pipeline = getattr(model, "regressor_", model)
    columns = list(pipeline.feature_names_in_)
    unknown = sorted(set(payload) - set(columns))
    missing = [c for c in ["Make", "Type", "Year"] if payload.get(c) in (None, "")]
    if unknown or missing:
        raise ValueError(f"unknown fields: {unknown}; missing required fields: {missing}")
    row = {}
    for c in columns:
        value = payload.get(c)
        if value in (None, ""):
            row[c] = np.nan            # filled by the imputer inside the pipeline
        elif c in NUMERIC:
            row[c] = float(value)
        else:
            row[c] = str(value)
    return pd.DataFrame([row], columns=columns)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify(status="ok", routes=["POST /predict/price", "POST /predict/gear"])


@app.post("/predict/price")
def predict_price():
    try:
        frame = to_frame(price_model, request.get_json(silent=True))
    except (ValueError, TypeError) as error:
        return jsonify(error=str(error)), 400
    price = float(price_model.predict(frame)[0])
    log.info("price input=%s prediction=%.0f", request.get_json(), price)
    return jsonify(predicted_price_sar=round(price))


@app.post("/predict/gear")
def predict_gear():
    try:
        frame = to_frame(gear_model, request.get_json(silent=True))
    except (ValueError, TypeError) as error:
        return jsonify(error=str(error)), 400
    label = str(gear_model.predict(frame)[0])
    confidence = float(gear_model.predict_proba(frame)[0].max())
    log.info("gear input=%s prediction=%s", request.get_json(), label)
    return jsonify(predicted_gear_type=label, confidence=round(confidence, 3))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
