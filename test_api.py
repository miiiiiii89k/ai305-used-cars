"""Call both endpoints of a running server."""
import json  # JSON handling
import urllib.request  # send HTTP requests without extra libraries

BASE = "http://localhost:8000"  # address of the app
car = {"Make": "Toyota", "Type": "Camry", "Year": 2018, "Origin": "Saudi", "Color": "White",  # sample car specs
       "Options": "Standard", "Engine_Size": 2.5, "Fuel_Type": "Gas", "Mileage": 90000,  # the rest of the specs
       "Region": "Riyadh"}  # region


def post(route, payload):  # sends a POST request and prints the reply
    request = urllib.request.Request(BASE + route, data=json.dumps(payload).encode(),  # build the request with a JSON body
                                     headers={"Content-Type": "application/json"})  # tell the server the content is JSON
    with urllib.request.urlopen(request) as response:  # send the request
        print(route, response.status, json.load(response))  # print the route, status code and reply


post("/predict/price", {**car, "Gear_Type": "Automatic"})  # price (gear type is added because it is a feature here)
post("/predict/gear", car)  # gear (no Gear_Type because that is what we predict)
