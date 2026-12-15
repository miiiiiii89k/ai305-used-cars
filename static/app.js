const form = document.querySelector('#carForm');  // نموذج إدخال السيارة
const demoButton = document.querySelector('#demoButton');  // زر تحميل المثال
const errorBox = document.querySelector('#errorBox');  // مربع رسالة الخطأ
const runButton = form.querySelector('button[type="submit"]');  // زر التشغيل

function payloadFromForm() {  // يحول حقول النموذج إلى كائن
  const data = Object.fromEntries(new FormData(form).entries());  // كل الحقول كاسم: قيمة
  for (const key of ['Year', 'Engine_Size', 'Mileage']) {  // الحقول الرقمية
    if (data[key] !== '') data[key] = Number(data[key]);  // نحولها من نص إلى رقم
  }
  return data;  // نرجع الكائن
}

function setLoading(isLoading) {  // يعطل الزر أثناء التشغيل
  runButton.disabled = isLoading;  // تعطيل أو تفعيل الزر
  runButton.querySelector('span').textContent = isLoading ? 'Running models...' : 'Run both models';  // نص الزر
}

function formatSar(value) { return new Intl.NumberFormat('en-US').format(Math.round(value)); }  // يعرض الرقم بفواصل الآلاف

async function requestPrediction(route, data) {  // يرسل المواصفات لمسار توقع
  const response = await fetch(route, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data) });  // طلب POST بجسم JSON
  const body = await response.json();  // قراءة الرد
  if (!response.ok) throw new Error(body.error || 'The model could not process these inputs.');  // لو الرد خطأ نرمي رسالته
  return body;  // نرجع الرد
}

form.addEventListener('submit', async (event) => {  // عند الضغط على تشغيل
  event.preventDefault();  // منع تحديث الصفحة
  errorBox.hidden = true;  // نخفي الخطأ السابق
  setLoading(true);  // نعطل الزر
  const data = payloadFromForm();  // مواصفات السيارة
  try {  // نحاول
    const [price, gear] = await Promise.all([  // نرسل الطلبين معًا وننتظر الاثنين
      requestPrediction('/predict/price', data),  // طلب السعر
      requestPrediction('/predict/gear', Object.fromEntries(Object.entries(data).filter(([key]) => key !== 'Gear_Type'))),  // طلب القير بدون Gear_Type
    ]);
    document.querySelector('#priceResult').textContent = formatSar(price.predicted_price_sar);  // عرض السعر
    document.querySelector('#heroPrice').textContent = formatSar(price.predicted_price_sar);  // عرضه في العنوان الكبير
    document.querySelector('#priceMessage').textContent = 'Estimated from the car profile and the trained price model.';  // رسالة السعر
    document.querySelector('#gearResult').textContent = gear.predicted_gear_type;  // عرض القير
    document.querySelector('#gearMessage').textContent = 'The model is most confident in this transmission class.';  // رسالة القير
    document.querySelector('#confidenceResult').textContent = `${Math.round(gear.confidence * 100)}%`;  // عرض الثقة كنسبة
    document.querySelector('#confidenceFill').style.width = `${gear.confidence * 100}%`;  // شريط الثقة
    document.querySelector('#resultTime').textContent = `Updated ${new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}`;  // وقت آخر تحديث
  } catch (error) {  // عند أي خطأ
    errorBox.textContent = error.message;  // نكتب رسالة الخطأ
    errorBox.hidden = false;  // نظهر المربع
  } finally { setLoading(false); }  // في كل الأحوال نعيد تفعيل الزر
});

demoButton.addEventListener('click', () => {  // عند الضغط على تحميل المثال
  const sample = {Make:'Toyota', Type:'Camry', Year:2018, Engine_Size:2.5, Mileage:90000, Origin:'Saudi', Color:'White', Options:'Standard', Fuel_Type:'Gas', Gear_Type:'Automatic', Region:'Riyadh'};  // مواصفات مثال
  for (const [key, value] of Object.entries(sample)) form.elements[key].value = value;  // نملأ الحقول بها
  form.elements.Make.focus();  // نضع المؤشر في أول حقل
});
