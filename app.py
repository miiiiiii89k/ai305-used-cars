"""Flask API: car price (regression) and transmission type (classification)."""
import logging  # لتسجيل الطلبات في السجل

import joblib  # لتحميل النماذج المحفوظة
import numpy as np  # مكتبة الحساب
import pandas as pd  # مكتبة الجداول
from flask import Flask, jsonify, render_template, request  # أدوات Flask للتطبيق

NUMERIC = ["Year", "Engine_Size", "Mileage"]  # الحقول الرقمية

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")  # شكل رسائل السجل
log = logging.getLogger("car-api")  # مسجّل التطبيق

price_model = joblib.load("models/regression.joblib")  # تحميل نموذج السعر (SVR)
gear_model = joblib.load("models/classification.joblib")  # تحميل نموذج القير (Random Forest)
app = Flask(__name__)  # إنشاء التطبيق


def to_frame(model, payload):  # يحول JSON إلى جدول من صف واحد بنفس أعمدة التدريب
    """One-row table with exactly the columns the model was trained on."""
    if not isinstance(payload, dict):  # لازم يكون كائن JSON
        raise ValueError("send a JSON object")  # خطأ يرجع للمستخدم
    pipeline = getattr(model, "regressor_", model)  # نموذج السعر ملفوف في regressor_، والقير لا
    columns = list(pipeline.feature_names_in_)  # أعمدة التدريب بالترتيب
    unknown = sorted(set(payload) - set(columns))  # حقول مرسلة لا يعرفها النموذج
    missing = [c for c in ["Make", "Type", "Year"] if payload.get(c) in (None, "")]  # الحقول الإلزامية الناقصة
    if unknown or missing:  # لو فيه حقل غريب أو ناقص
        raise ValueError(f"unknown fields: {unknown}; missing required fields: {missing}")  # نرجع رسالة الخطأ
    row = {}  # صف السيارة الجديدة
    for c in columns:  # لكل عمود في التدريب
        value = payload.get(c)  # القيمة المرسلة (أو None)
        if value in (None, ""):  # لو فارغة
            row[c] = np.nan            # filled by the imputer inside the pipeline
        elif c in NUMERIC:  # لو العمود رقمي
            row[c] = float(value)  # نحولها لرقم عشري
        else:  # وإلا فهي نص
            row[c] = str(value)  # نحولها لنص
    return pd.DataFrame([row], columns=columns)  # جدول بصف واحد جاهز للنموذج


@app.get("/")  # مسار الصفحة الرئيسية
def home():  # تعرض صفحة الويب
    return render_template("index.html")  # ترجع ملف الصفحة


@app.get("/api/health")  # مسار فحص التشغيل
def health():  # ترجع حالة التطبيق
    return jsonify(status="ok", routes=["POST /predict/price", "POST /predict/gear"])  # JSON بالحالة والمسارات


@app.post("/predict/price")  # مسار توقع السعر
def predict_price():  # تستقبل المواصفات وترجع السعر
    try:  # نحاول بناء الجدول
        frame = to_frame(price_model, request.get_json(silent=True))  # قراءة JSON (بدون خطأ لو فاسد) وتحويله
    except (ValueError, TypeError) as error:  # لو مدخلات غير صالحة
        return jsonify(error=str(error)), 400  # نرجع الخطأ برمز 400
    price = float(price_model.predict(frame)[0])  # توقع السعر بالريال
    log.info("price input=%s prediction=%.0f", request.get_json(), price)  # نسجل المدخلات والتوقع
    return jsonify(predicted_price_sar=round(price))  # نرجع السعر مقربًا


@app.post("/predict/gear")  # مسار توقع القير
def predict_gear():  # تستقبل المواصفات وترجع نوع القير
    try:  # نحاول بناء الجدول
        frame = to_frame(gear_model, request.get_json(silent=True))  # قراءة JSON وتحويله
    except (ValueError, TypeError) as error:  # لو مدخلات غير صالحة
        return jsonify(error=str(error)), 400  # نرجع الخطأ برمز 400
    label = str(gear_model.predict(frame)[0])  # نوع القير المتوقع
    confidence = float(gear_model.predict_proba(frame)[0].max())  # أعلى احتمال بين الفئتين
    log.info("gear input=%s prediction=%s", request.get_json(), label)  # نسجل المدخلات والتوقع
    return jsonify(predicted_gear_type=label, confidence=round(confidence, 3))  # نرجع القير والثقة


if __name__ == "__main__":  # عند التشغيل المباشر فقط
    app.run(host="0.0.0.0", port=8000)  # تشغيل الخادم على المنفذ 8000
