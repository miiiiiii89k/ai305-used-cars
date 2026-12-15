const form = document.querySelector('#carForm');  // the car input form
const demoButton = document.querySelector('#demoButton');  // the "load sample" button
const errorBox = document.querySelector('#errorBox');  // the error message box
const runButton = form.querySelector('button[type="submit"]');  // the run button

function payloadFromForm() {  // turns the form fields into an object
  const data = Object.fromEntries(new FormData(form).entries());  // all fields as name: value
  for (const key of ['Year', 'Engine_Size', 'Mileage']) {  // numeric fields
    if (data[key] !== '') data[key] = Number(data[key]);  // convert from text to number
  }
  return data;  // return the object
}

function setLoading(isLoading) {  // disables the button while running
  runButton.disabled = isLoading;  // disable or enable the button
  runButton.querySelector('span').textContent = isLoading ? 'Running models...' : 'Run both models';  // button text
}

function formatSar(value) { return new Intl.NumberFormat('en-US').format(Math.round(value)); }  // formats the number with thousands separators

async function requestPrediction(route, data) {  // sends the specs to a prediction route
  const response = await fetch(route, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data) });  // POST request with a JSON body
  const body = await response.json();  // read the reply
  if (!response.ok) throw new Error(body.error || 'The model could not process these inputs.');  // if the reply is an error, throw its message
  return body;  // return the reply
}

form.addEventListener('submit', async (event) => {  // when Run is pressed
  event.preventDefault();  // stop the page from reloading
  errorBox.hidden = true;  // hide the previous error
  setLoading(true);  // disable the button
  const data = payloadFromForm();  // the car specs
  try {  // try
    const [price, gear] = await Promise.all([  // send both requests together and wait for both
      requestPrediction('/predict/price', data),  // price request
      requestPrediction('/predict/gear', Object.fromEntries(Object.entries(data).filter(([key]) => key !== 'Gear_Type'))),  // gear request without Gear_Type
    ]);
    document.querySelector('#priceResult').textContent = formatSar(price.predicted_price_sar);  // show the price
    document.querySelector('#heroPrice').textContent = formatSar(price.predicted_price_sar);  // show it in the big heading
    document.querySelector('#priceMessage').textContent = 'Estimated from the car profile and the trained price model.';  // price message
    document.querySelector('#gearResult').textContent = gear.predicted_gear_type;  // show the gear type
    document.querySelector('#gearMessage').textContent = 'The model is most confident in this transmission class.';  // gear message
    document.querySelector('#confidenceResult').textContent = `${Math.round(gear.confidence * 100)}%`;  // show the confidence as a percentage
    document.querySelector('#confidenceFill').style.width = `${gear.confidence * 100}%`;  // confidence bar
    document.querySelector('#resultTime').textContent = `Updated ${new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}`;  // time of the last update
  } catch (error) {  // on any error
    errorBox.textContent = error.message;  // write the error message
    errorBox.hidden = false;  // show the box
  } finally { setLoading(false); }  // in every case, re-enable the button
});

demoButton.addEventListener('click', () => {  // when "load sample" is pressed
  const sample = {Make:'Toyota', Type:'Camry', Year:2018, Engine_Size:2.5, Mileage:90000, Origin:'Saudi', Color:'White', Options:'Standard', Fuel_Type:'Gas', Gear_Type:'Automatic', Region:'Riyadh'};  // sample specs
  for (const [key, value] of Object.entries(sample)) form.elements[key].value = value;  // fill the fields with them
  form.elements.Make.focus();  // put the cursor in the first field
});
