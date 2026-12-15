"""Shared data loading, cleaning and preprocessing for all tasks."""
from pathlib import Path  # for working with file paths

import numpy as np  # math library
import pandas as pd  # table library
from sklearn.compose import ColumnTransformer  # applies different preprocessing to each group of columns
from sklearn.impute import SimpleImputer  # fills missing values
from sklearn.pipeline import Pipeline  # chain of steps
from sklearn.preprocessing import OneHotEncoder, StandardScaler  # text to 0/1 columns, and scaling of numbers

ROOT = Path(__file__).resolve().parents[1]  # project folder (one level above src)
DATA_PATH = ROOT / "data" / "UsedCarsSA_Unclean_EN.csv"  # path of the raw data file
MODELS_DIR = ROOT / "models"  # folder where models are saved

NUMERIC = ["Year", "Engine_Size", "Mileage"]  # numeric columns
CATEGORICAL = ["Make", "Type", "Origin", "Color", "Options", "Fuel_Type", "Gear_Type", "Region"]  # categorical columns
RANDOM_STATE = 42  # fixed seed so the split and results repeat
MIN_PRICE = 5000          # SAR; lower values are treated as down payments / typing errors
MAX_MILEAGE = 1_000_000   # km; larger values are implausible


def load_raw():  # read the raw data
    return pd.read_csv(DATA_PATH)  # read a CSV file into a table


def clean(df):  # cleaning with fixed rules (nothing is learned from the data)
    """Rule-based cleaning only. Anything learned from data (imputing, scaling,
    encoding) happens inside the pipeline, after the train/test split."""
    df = df.drop(columns=["Link", "Condition"])          # identifier and constant column
    df = df.drop_duplicates().reset_index(drop=True)  # drop duplicate rows and renumber
    df["Price"] = pd.to_numeric(df["Price"].replace("Negotiable", 0)).astype(int)  # "Negotiable" becomes 0 (unknown); price becomes an integer
    df["Mileage"] = df["Mileage"].where(df["Mileage"] <= MAX_MILEAGE)  # mileage above the limit becomes missing
    return df  # return the clean table


def preprocessor(numeric, categorical):  # builds the preprocessing that learns from training data only
    num = Pipeline([("impute", SimpleImputer(strategy="median")),  # numbers: fill gaps with the median
                    ("scale", StandardScaler())])  # then scale (mean 0, standard deviation 1)
    cat = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Missing")),  # text: a gap becomes the category "Missing"
                    ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",  # then one 0/1 column per category; an unseen category counts as rare
                                             min_frequency=5, sparse_output=False))])  # categories seen fewer than 5 times are grouped as rare
    return ColumnTransformer([("num", num, numeric), ("cat", cat, categorical)])  # apply each step to its columns and join the output
