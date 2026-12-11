"""Call both endpoints of a running server."""
import json
import urllib.request

BASE = "http://localhost:8000"
car = {"Make": "Toyota", "Type": "Camry", "Year": 2018, "Origin": "Saudi", "Color": "White",
       "Options": "Standard", "Engine_Size": 2.5, "Fuel_Type": "Gas", "Mileage": 90000,
       "Region": "Riyadh"}


def post(route, payload):
    request = urllib.request.Request(BASE + route, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request) as response:
        print(route, response.status, json.load(response))


post("/predict/price", {**car, "Gear_Type": "Automatic"})
post("/predict/gear", car)
