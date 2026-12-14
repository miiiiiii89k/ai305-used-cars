const form = document.querySelector('#carForm');
const demoButton = document.querySelector('#demoButton');
const errorBox = document.querySelector('#errorBox');
const runButton = form.querySelector('button[type="submit"]');

function payloadFromForm() {
  const data = Object.fromEntries(new FormData(form).entries());
  for (const key of ['Year', 'Engine_Size', 'Mileage']) {
    if (data[key] !== '') data[key] = Number(data[key]);
  }
  return data;
}

function setLoading(isLoading) {
  runButton.disabled = isLoading;
  runButton.querySelector('span').textContent = isLoading ? 'Running models...' : 'Run both models';
}

function formatSar(value) { return new Intl.NumberFormat('en-US').format(Math.round(value)); }

async function requestPrediction(route, data) {
  const response = await fetch(route, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data) });
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || 'The model could not process these inputs.');
  return body;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  errorBox.hidden = true;
  setLoading(true);
  const data = payloadFromForm();
  try {
    const [price, gear] = await Promise.all([
      requestPrediction('/predict/price', data),
      requestPrediction('/predict/gear', Object.fromEntries(Object.entries(data).filter(([key]) => key !== 'Gear_Type'))),
    ]);
    document.querySelector('#priceResult').textContent = formatSar(price.predicted_price_sar);
    document.querySelector('#heroPrice').textContent = formatSar(price.predicted_price_sar);
    document.querySelector('#priceMessage').textContent = 'Estimated from the car profile and the trained price model.';
    document.querySelector('#gearResult').textContent = gear.predicted_gear_type;
    document.querySelector('#gearMessage').textContent = 'The model is most confident in this transmission class.';
    document.querySelector('#confidenceResult').textContent = `${Math.round(gear.confidence * 100)}%`;
    document.querySelector('#confidenceFill').style.width = `${gear.confidence * 100}%`;
    document.querySelector('#resultTime').textContent = `Updated ${new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}`;
  } catch (error) {
    errorBox.textContent = error.message;
    errorBox.hidden = false;
  } finally { setLoading(false); }
});

demoButton.addEventListener('click', () => {
  const sample = {Make:'Toyota', Type:'Camry', Year:2018, Engine_Size:2.5, Mileage:90000, Origin:'Saudi', Color:'White', Options:'Standard', Fuel_Type:'Gas', Gear_Type:'Automatic', Region:'Riyadh'};
  for (const [key, value] of Object.entries(sample)) form.elements[key].value = value;
  form.elements.Make.focus();
});
