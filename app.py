"""Flask API: car price (regression) and transmission type (classification)."""
import logging  # to log requests

import joblib  # to load the saved models
import numpy as np  # math library
import pandas as pd  # table library
from flask import Flask, jsonify, render_template, request  # Flask tools for the app

NUMERIC = ["Year", "Engine_Size", "Mileage"]  # numeric fields

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")  # format of the log messages
log = logging.getLogger("car-api")  # the app logger

price_model = joblib.load("models/regression.joblib")  # load the price model (SVR)
gear_model = joblib.load("models/classification.joblib")  # load the gear model (Random Forest)
app = Flask(__name__)  # create the app


def to_frame(model, payload):  # turns the JSON into a one-row table with the training columns
    """One-row table with exactly the columns the model was trained on."""
    if not isinstance(payload, dict):  # must be a JSON object
        raise ValueError("send a JSON object")  # error sent back to the user
    pipeline = getattr(model, "regressor_", model)  # the price model is wrapped in regressor_, the gear model is not
    columns = list(pipeline.feature_names_in_)  # training columns in order
    unknown = sorted(set(payload) - set(columns))  # sent fields the model does not know
    missing = [c for c in ["Make", "Type", "Year"] if payload.get(c) in (None, "")]  # required fields that are missing
    if unknown or missing:  # if a field is unknown or missing
        raise ValueError(f"unknown fields: {unknown}; missing required fields: {missing}")  # return the error message
    row = {}  # row for the new car
    for c in columns:  # for each training column
        value = payload.get(c)  # the value sent (or None)
        if value in (None, ""):  # if empty
            row[c] = np.nan            # filled by the imputer inside the pipeline
        elif c in NUMERIC:  # if the column is numeric
            row[c] = float(value)  # convert to a float
        else:  # otherwise it is text
            row[c] = str(value)  # convert to a string
    return pd.DataFrame([row], columns=columns)  # one-row table ready for the model


@app.get("/")  # home page route
def home():  # serves the web page
    return render_template("index.html")  # returns the page file


@app.get("/api/health")  # health-check route
def health():  # returns the app status
    return jsonify(status="ok", routes=["POST /predict/price", "POST /predict/gear"])  # JSON with the status and routes


@app.post("/predict/price")  # price prediction route
def predict_price():  # receives the specs and returns the price
    try:  # try to build the table
        frame = to_frame(price_model, request.get_json(silent=True))  # read the JSON (no error if malformed) and convert it
    except (ValueError, TypeError) as error:  # if the input is invalid
        return jsonify(error=str(error)), 400  # return the error with status 400
    price = float(price_model.predict(frame)[0])  # predicted price in SAR
    log.info("price input=%s prediction=%.0f", request.get_json(), price)  # log the input and the prediction
    return jsonify(predicted_price_sar=round(price))  # return the rounded price


@app.post("/predict/gear")  # gear prediction route
def predict_gear():  # receives the specs and returns the gear type
    try:  # try to build the table
        frame = to_frame(gear_model, request.get_json(silent=True))  # read the JSON and convert it
    except (ValueError, TypeError) as error:  # if the input is invalid
        return jsonify(error=str(error)), 400  # return the error with status 400
    label = str(gear_model.predict(frame)[0])  # predicted gear type
    confidence = float(gear_model.predict_proba(frame)[0].max())  # highest probability of the two classes
    log.info("gear input=%s prediction=%s", request.get_json(), label)  # log the input and the prediction
    return jsonify(predicted_gear_type=label, confidence=round(confidence, 3))  # return the gear type and the confidence


if __name__ == "__main__":  # only when run directly
    app.run(host="0.0.0.0", port=8000)  # start the server on port 8000
