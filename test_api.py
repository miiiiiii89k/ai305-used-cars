"""Call both endpoints of a running server."""
import json  # التعامل مع JSON
import urllib.request  # إرسال طلبات HTTP بدون مكتبات خارجية

BASE = "http://localhost:8000"  # عنوان التطبيق
car = {"Make": "Toyota", "Type": "Camry", "Year": 2018, "Origin": "Saudi", "Color": "White",  # مواصفات سيارة تجريبية
       "Options": "Standard", "Engine_Size": 2.5, "Fuel_Type": "Gas", "Mileage": 90000,  # بقية المواصفات
       "Region": "Riyadh"}  # المنطقة


def post(route, payload):  # يرسل طلب POST ويطبع الرد
    request = urllib.request.Request(BASE + route, data=json.dumps(payload).encode(),  # نبني الطلب والجسم JSON
                                     headers={"Content-Type": "application/json"})  # نخبر الخادم أن المحتوى JSON
    with urllib.request.urlopen(request) as response:  # نرسل الطلب
        print(route, response.status, json.load(response))  # نطبع المسار ورمز الحالة والرد


post("/predict/price", {**car, "Gear_Type": "Automatic"})  # السعر (نضيف القير لأنه مدخل هنا)
post("/predict/gear", car)  # القير (بدون Gear_Type لأنه المطلوب)
