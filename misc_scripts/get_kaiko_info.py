import os
import requests

# ─── Configure ────────────────────────────────────────────────────────────────

API_KEY = os.getenv("KAIKO_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "Kaiko API key not found. "
        "Please set the environment variable KAIKO_API_KEY."
    )

BASE_URL = "https://reference-data-api.kaiko.io/v1"
HEADERS = {
    "Accept": "application/json",
    "X-Api-Key": API_KEY,
}


def get_exchanges():
    """
    Retrieve all exchange codes.
    Endpoint: /exchanges :contentReference[oaicite:0]{index=0}
    """
    url = f"{BASE_URL}/exchanges"
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("data", [])


def get_instruments(
    exchange_code=None,
    base_asset=None,
    quote_asset=None,
    code=None,
    kaiko_legacy_symbol=None,
    cls=None,
    trade_start_timestamp=None,
    trade_end_timestamp=None,
    trade_count_min=None,
    trade_count_max=None,
    with_list_pools=False,
    page_size=None,
    continuation_token=None,
    order_by=None,
    order=None,
    blockchain=None,
):
    """
    Retrieve instruments (trading pairs) with optional filters.
    Endpoint: /instruments :contentReference[oaicite:1]{index=1}

    All parameters are optional. Pass strings or numbers; booleans will be lowercased.
    """
    url = f"{BASE_URL}/instruments"
    params = {}

    # map our arguments into query params
    if exchange_code:
        params["exchange_code"] = exchange_code
    if base_asset:
        params["base_asset"] = base_asset
    if quote_asset:
        params["quote_asset"] = quote_asset
    if code:
        params["code"] = code
    if kaiko_legacy_symbol:
        params["kaiko_legacy_symbol"] = kaiko_legacy_symbol
    if cls:
        params["class"] = cls
    if trade_start_timestamp:
        params["trade_start_timestamp"] = trade_start_timestamp
    if trade_end_timestamp:
        params["trade_end_timestamp"] = trade_end_timestamp
    if trade_count_min is not None:
        params["trade_count_min"] = trade_count_min
    if trade_count_max is not None:
        params["trade_count_max"] = trade_count_max
    if with_list_pools:
        params["with_list_pools"] = "true"
    if page_size:
        params["page_size"] = page_size
    if continuation_token:
        params["continuation_token"] = continuation_token
    if order_by:
        params["orderBy"] = order_by
    if order in (1, -1):
        params["order"] = order
    if blockchain:
        params["blockchain"] = blockchain

    resp = requests.get(url, headers=HEADERS, params=params)
    resp.raise_for_status()
    return resp.json()


# ─── Usage Example ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Fetch and print all exchanges
    # exchanges = get_exchanges()
    # print("Exchanges:", exchanges)

    # # Fetch and print the first page of spot BTC/USD pairs on Binance (code = 'binance')
    instruments = get_instruments(
        exchange_code="okex",
        cls="perpetual-future",
    )
    print("Instruments:", instruments)

