"""Shared data loading, cleaning and preprocessing for all tasks."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "UsedCarsSA_Unclean_EN.csv"
MODELS_DIR = ROOT / "models"

NUMERIC = ["Year", "Engine_Size", "Mileage"]
CATEGORICAL = ["Make", "Type", "Origin", "Color", "Options", "Fuel_Type", "Gear_Type", "Region"]
RANDOM_STATE = 42
MIN_PRICE = 5000          # SAR; lower values are treated as down payments / typing errors
MAX_MILEAGE = 1_000_000   # km; larger values are implausible


def load_raw():
    return pd.read_csv(DATA_PATH)


def clean(df):
    """Rule-based cleaning only. Anything learned from data (imputing, scaling,
    encoding) happens inside the pipeline, after the train/test split."""
    df = df.drop(columns=["Link", "Condition"])          # identifier and constant column
    df = df.drop_duplicates().reset_index(drop=True)
    df["Price"] = pd.to_numeric(df["Price"].replace("Negotiable", 0)).astype(int)
    df["Mileage"] = df["Mileage"].where(df["Mileage"] <= MAX_MILEAGE)
    return df


def preprocessor(numeric, categorical):
    num = Pipeline([("impute", SimpleImputer(strategy="median")),
                    ("scale", StandardScaler())])
    cat = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
                    ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                             min_frequency=5, sparse_output=False))])
    return ColumnTransformer([("num", num, numeric), ("cat", cat, categorical)])
