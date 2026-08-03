

import os
import requests

API_KEY = os.getenv("COINAPI_API_KEY")
if API_KEY is None:
    raise RuntimeError("COINAPI_API_KEY is not set")

BASE_URL = "https://rest.coinapi.io/v1"
HEADERS = {
    "Accept": "text/plain",
    "Authorization": f"{API_KEY}",
}

def get_exchanges():
    """
    We would be using the following:
        "exchange_id": "BINANCEFTS",
        "exchange_id": "OKEX",
    """
    payload = {}
    url = f"{BASE_URL}/exchanges"
    response = requests.request("GET", url, headers=HEADERS, data=payload)
    data = response.json()
    return data

def get_instruments(exchange_id):
    payload = {}
    url = f"{BASE_URL}/symbols/map/{exchange_id}"
    response = requests.request("GET", url, headers=HEADERS, data=payload)
    data = response.json()
    return data








