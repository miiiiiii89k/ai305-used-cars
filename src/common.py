"""Shared data loading, cleaning and preprocessing for all tasks."""
from pathlib import Path  # للتعامل مع مسارات الملفات

import numpy as np  # مكتبة الحساب
import pandas as pd  # مكتبة الجداول
from sklearn.compose import ColumnTransformer  # يطبق معالجة مختلفة على كل مجموعة أعمدة
from sklearn.impute import SimpleImputer  # يملأ القيم الفارغة
from sklearn.pipeline import Pipeline  # سلسلة خطوات
from sklearn.preprocessing import OneHotEncoder, StandardScaler  # تحويل النص لأعمدة 0/1، وتوحيد مقياس الأرقام

ROOT = Path(__file__).resolve().parents[1]  # مجلد المشروع (فوق مجلد src)
DATA_PATH = ROOT / "data" / "UsedCarsSA_Unclean_EN.csv"  # مسار ملف البيانات الخام
MODELS_DIR = ROOT / "models"  # مجلد حفظ النماذج

NUMERIC = ["Year", "Engine_Size", "Mileage"]  # الأعمدة الرقمية
CATEGORICAL = ["Make", "Type", "Origin", "Color", "Options", "Fuel_Type", "Gear_Type", "Region"]  # الأعمدة النصية
RANDOM_STATE = 42  # رقم ثابت ليتكرر نفس التقسيم والنتائج
MIN_PRICE = 5000          # SAR; lower values are treated as down payments / typing errors
MAX_MILEAGE = 1_000_000   # km; larger values are implausible


def load_raw():  # قراءة البيانات الخام
    return pd.read_csv(DATA_PATH)  # قراءة ملف CSV إلى جدول


def clean(df):  # تنظيف بقواعد ثابتة (لا تتعلم من البيانات)
    """Rule-based cleaning only. Anything learned from data (imputing, scaling,
    encoding) happens inside the pipeline, after the train/test split."""
    df = df.drop(columns=["Link", "Condition"])          # identifier and constant column
    df = df.drop_duplicates().reset_index(drop=True)  # حذف الصفوف المكررة وإعادة الترقيم
    df["Price"] = pd.to_numeric(df["Price"].replace("Negotiable", 0)).astype(int)  # "Negotiable" يصير 0 (غير معروف) والسعر رقمًا صحيحًا
    df["Mileage"] = df["Mileage"].where(df["Mileage"] <= MAX_MILEAGE)  # الممشى الأكبر من الحد يصير فراغًا
    return df  # نرجع الجدول النظيف


def preprocessor(numeric, categorical):  # يبني المعالجة التي تتعلم من التدريب فقط
    num = Pipeline([("impute", SimpleImputer(strategy="median")),  # الأرقام: نملأ الفراغ بالوسيط
                    ("scale", StandardScaler())])  # ثم نوحد المقياس (متوسط 0 وانحراف 1)
    cat = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Missing")),  # النصوص: الفراغ يصير فئة Missing
                    ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",  # ثم عمود 0/1 لكل فئة، والفئة الجديدة تعامل كنادرة
                                             min_frequency=5, sparse_output=False))])  # الفئة الأقل من 5 مرات تُجمع مع النادرة
    return ColumnTransformer([("num", num, numeric), ("cat", cat, categorical)])  # نطبق كل معالجة على أعمدتها ونجمع الناتج
