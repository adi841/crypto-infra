
import pandas as pd
import requests   
import json
import os
import datetime as dt

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

##
LOT_SIZE = 1
# MIN_ORDER_SIZE = 50 # 50 USDT. Since we would be sending the orders in USDT and not quantity.
# MIN_QTY_INCREMENT = 1 # 1 USDT. Since we would be sending the orders in USDT and not quantity.

def get_kemet_symbol_info(type_: str, exchange: str):
    url = f"https://api.demo.kemettrading.com/api/instruments/{type_}/{exchange}"
    headers = {"accept": "application/json"}
    response = requests.get(url, headers=headers)

    data = response.json()["data"]
    return data


##
def dump_kemet_symbol_info_okx():
    OKX_UNDERLYING_MAPPING = { # Underlying:Kemet symbol
        "BTC-USDT-SWAP": "BTC-USDT.PERP",
        "ETH-USDT-SWAP": "ETH-USDT.PERP",
        "SOL-USDT-SWAP": "SOL-USDT.PERP",
        "XRP-USDT-SWAP": "XRP-USDT.PERP",
        "DOGE-USDT-SWAP": "DOGE-USDT.PERP",
        "ADA-USDT-SWAP": "ADA-USDT.PERP",
        "DOT-USDT-SWAP": "DOT-USDT.PERP",
        "LINK-USDT-SWAP": "LINK-USDT.PERP"
    }

    ##
    data = get_kemet_symbol_info("PERPETUAL", "OKX")

    ##
    for info in data:
        if info["name"] not in OKX_UNDERLYING_MAPPING.keys():
            continue
        
        kemet_symbol = info["name"]
        underlying = OKX_UNDERLYING_MAPPING[info["name"]]
        expiry_date = dt.date(2100, 1, 1)

        ##
        tick_size = info["tickSizeSteps"][0]["tickSize"]
        exchange = info["exchange"]
        kemet_instrument_id = info["id"]
        min_order_size = info["minOrderSize"]

        additional_info = {
            "min_order_size": min_order_size,
            "min_qty_increment": info["quantityIncrement"]
        }
        print(kemet_symbol, underlying, expiry_date, tick_size, exchange, kemet_instrument_id)
        write_symbol_info(underlying, LOT_SIZE, tick_size, MIN_ORDER_SIZE, MIN_QTY_INCREMENT, underlying, expiry_date, "perp", kemet_instrument_id, exchange, kemet_symbol, additional_info)


def dump_treadfi_symbol_info_binance():
    
    BINANCE_TREADFI_MAPPING = { # binance_symbol:Treadfi symbol
        "BTCUSDT": "BTC:PERP-USDT",
        "ETHUSDT": "ETH:PERP-USDT",
        "SOLUSDT": "SOL:PERP-USDT",
        "XRPUSDT": "XRP:PERP-USDT",
        "DOGEUSDT": "DOGE:PERP-USDT",
        "ADAUSDT": "ADA:PERP-USDT",
        "AVAXUSDT": "AVAX:PERP-USDT",
        "LINKUSDT": "LINK:PERP-USDT",
        "BNBUSDT": "BNB:PERP-USDT",
        "DOTUSDT": "DOT:PERP-USDT",
        "UNIUSDT": "UNI:PERP-USDT",
    }

    BINANCE_UNDERLYING_MAPPING = { # binance_symbol:Underlying
        "BTCUSDT": "BTC-USDT.PERP",
        "ETHUSDT": "ETH-USDT.PERP",
        "SOLUSDT": "SOL-USDT.PERP",
        "XRPUSDT": "XRP-USDT.PERP",
        "DOGEUSDT": "DOGE-USDT.PERP",
        "ADAUSDT": "ADA-USDT.PERP",
        "AVAXUSDT": "AVAX-USDT.PERP",
        "LINKUSDT": "LINK-USDT.PERP",
        "BNBUSDT": "BNB-USDT.PERP",
        "DOTUSDT": "DOT-USDT.PERP",
        "UNIUSDT": "UNI-USDT.PERP",
    }

    ##
    url = "https://fapi.binance.com/fapi/v1/exchangeInfo"
    response = requests.get(url, headers={"accept": "application/json"})
    result = response.json()

    ##
    for info in result["symbols"]:
        if info["symbol"] not in BINANCE_TREADFI_MAPPING.keys():
            continue

        exchange_symbol = info["symbol"]
        oems_symbol = BINANCE_TREADFI_MAPPING[exchange_symbol]
        underlying = BINANCE_UNDERLYING_MAPPING[exchange_symbol]

        expiry_date = dt.date(2100, 1, 1)

        ##
        filters = {f["filterType"]: f for f in info["filters"]}
        tick_size = filters["PRICE_FILTER"]["tickSize"]

        min_order_size = float(filters["LOT_SIZE"]["minQty"])
        min_qty_increment = float(filters["LOT_SIZE"]["stepSize"])
        min_order_size = round(min_order_size, 10)
        min_qty_increment = round(min_qty_increment, 10)

        exchange = "Binance"
        kemet_instrument_id = None

        additional_info = {
            "oems_symbol": oems_symbol,
        }

        print(oems_symbol, underlying, expiry_date, tick_size, exchange, kemet_instrument_id)
        write_symbol_info(underlying, LOT_SIZE, tick_size, min_order_size, min_qty_increment, underlying, expiry_date, "perp", kemet_instrument_id, exchange, exchange_symbol, additional_info)


def dump_treadfi_symbol_info_okx():
    OKX_TREADFI_MAPPING = { # okx_symbol:Treadfi symbol
        "BTC-USDT-SWAP": "BTC:PERP-USDT",
        "ETH-USDT-SWAP": "ETH:PERP-USDT",
        "SOL-USDT-SWAP": "SOL:PERP-USDT",
        "XRP-USDT-SWAP": "XRP:PERP-USDT",
        "DOGE-USDT-SWAP": "DOGE:PERP-USDT",
        "ADA-USDT-SWAP": "ADA:PERP-USDT",
        "AVAX-USDT-SWAP": "AVAX:PERP-USDT",
        "LINK-USDT-SWAP": "LINK:PERP-USDT",
        "BNB-USDT-SWAP": "BNB:PERP-USDT",
        "DOT-USDT-SWAP": "DOT:PERP-USDT",
        "UNI-USDT-SWAP": "UNI:PERP-USDT",
    }

    OKX_UNDERLYING_MAPPING = { # okx_symbol:Underlying
        "BTC-USDT-SWAP": "BTC-USDT.PERP",
        "ETH-USDT-SWAP": "ETH-USDT.PERP",
        "SOL-USDT-SWAP": "SOL-USDT.PERP",
        "XRP-USDT-SWAP": "XRP-USDT.PERP",
        "DOGE-USDT-SWAP": "DOGE-USDT.PERP",
        "ADA-USDT-SWAP": "ADA-USDT.PERP",
        "AVAX-USDT-SWAP": "AVAX-USDT.PERP",
        "LINK-USDT-SWAP": "LINK-USDT.PERP",
        "BNB-USDT-SWAP": "BNB-USDT.PERP",
        "DOT-USDT-SWAP": "DOT-USDT.PERP",
        "UNI-USDT-SWAP": "UNI-USDT.PERP",
    }

    ##
    from okx.PublicData import PublicAPI

    publicDataAPI = PublicAPI(flag = "0") # "0" -> live env, "1" -> test env
    result = publicDataAPI.get_instruments(instType = "SWAP")

    ##
    for info in result["data"]:
        if info["instId"] not in OKX_TREADFI_MAPPING.keys():
            continue

        exchange_symbol = info["instId"]
        oems_symbol = OKX_TREADFI_MAPPING[exchange_symbol]
        underlying = OKX_UNDERLYING_MAPPING[exchange_symbol]

        expiry_date = dt.date(2100, 1, 1)

        ##
        tick_size = info["tickSz"]
        exchange = "OKX"
        kemet_instrument_id = None
        
        min_order_size = float(info["minSz"]) * float(info["ctVal"])
        min_qty_increment = float(info["lotSz"]) * float(info["ctVal"])

        min_order_size = round(min_order_size, 10)
        min_qty_increment = round(min_qty_increment, 10)
        additional_info = {
            "oems_symbol": oems_symbol,
            # "min_order_size": float(info["minSz"]) * float(info["ctVal"]),
        }

        print(oems_symbol, underlying, expiry_date, tick_size, exchange, kemet_instrument_id)
        write_symbol_info(underlying, LOT_SIZE, tick_size, min_order_size, min_qty_increment, underlying, expiry_date, "perp", kemet_instrument_id, exchange, exchange_symbol, additional_info)


def write_symbol_info(underlying, lot_size, tick_size, min_order_size, min_qty_inc, oems_symbol, expiry_date, symbol_type, kemet_instrument_id, exchange, exchange_symbol, additional_info=None):
    ## additional_info -> jsonb
    """
    For crypto, symbol and underlying are the same. (BTC-USDT.PERP and BTC-USDT.PERP)
    """
    assert underlying == oems_symbol, "Underlying and oems_symbol are not the same"
    assert underlying != exchange_symbol, "Underlying and exchange_symbol are the same"
    
    insert_query = """
        INSERT INTO symbol_info (
            symbol, lot_size, tick_size, min_order_size, min_qty_inc, underlying, 
            expiry_date, symbol_type, kemet_instrument_id, exchange, exchange_symbol, additional_info
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (symbol, expiry_date, exchange) DO UPDATE
        SET kemet_instrument_id = EXCLUDED.kemet_instrument_id, exchange = EXCLUDED.exchange, exchange_symbol = EXCLUDED.exchange_symbol
        """

    if additional_info is None:
        additional_info = {}
    elif isinstance(additional_info, dict):
        additional_info = json.dumps(additional_info)
    else:
        raise ValueError("additional_info must be a dictionary or None")

    conn, cursor = connect_postgre("tsdbadmin")
    cursor.execute(insert_query, (underlying, lot_size, tick_size, min_order_size, min_qty_inc, oems_symbol, expiry_date, symbol_type, kemet_instrument_id, exchange, exchange_symbol, additional_info))
    conn.commit()
    cursor.close()
    conn.close()


if __name__ == "__main__":
    # dump_treadfi_symbol_info_okx()
    # dump_kemet_symbol_info_okx()
    dump_treadfi_symbol_info_binance()

