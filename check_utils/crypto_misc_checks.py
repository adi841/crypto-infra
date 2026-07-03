
import hjson
import os

def get_shm_csv_file(filepath):
    """
    Reads a CSV file and returns a DataFrame.
    """
    import pandas as pd
    df = pd.read_csv(filepath)
    return df


def check_binance_data_config(filepath):
    with open(filepath, 'r') as f:
        config = hjson.load(f)

    ##
    symbol_mapping = config["symbol_mapping"]
    subscribe_dict = config["subscribe"]
    for symbol, subscribe_details in subscribe_dict.items():
        check_dict = {
            "kline_1min": 0,
            "aggregate_trade": 0,
            "depth": 0,
        }
        for subcribe_str in subscribe_details:
            if subcribe_str == f"{symbol.lower()}@kline_1m":
                check_dict["kline_1min"] = 1
            elif subcribe_str == f"{symbol.lower()}@aggTrade":
                check_dict["aggregate_trade"] = 1
            elif subcribe_str == f"{symbol.lower()}@depth5@500ms":
                check_dict["depth"] = 1
        
        ##
        if not any(check_dict.values()): # all
            raise ValueError(f"Missing subscription for {symbol}: {check_dict}")

        ##
        assert symbol in symbol_mapping.keys(), f"Symbol {symbol} not found in symbol_mapping"
    
    ## Add a check for shm_tradefi_symbols_indx
    csv_file_path = os.path.join(os.path.dirname(filepath), "shm_tradefi_symbols_indx.csv")
    shm_df = get_shm_csv_file(csv_file_path)

    for sym in symbol_mapping.values():
        assert sym in shm_df["Symbol"].values, f"Symbol {sym} not found in shm_tradefi_symbols_indx.csv"

        
def check_kaiko_data_config(filepath):
    with open(filepath, 'r') as f:
        config = hjson.load(f)

    ##
    csv_file_path = os.path.join(os.path.dirname(filepath), "shm_tradefi_symbols_indx.csv")
    shm_df = get_shm_csv_file(csv_file_path)

    symbol_mapping = config["symbol_mapping"]
    for symbol in symbol_mapping.values():
        assert symbol in shm_df["Symbol"].values, f"Symbol {symbol} not found in shm_tradefi_symbols_indx.csv"

    ##
    exchanges_ls = ["okx", "binance"]
    for exchange in exchanges_ls:
        for symbols in config[exchange]:
            assert symbols in symbol_mapping.keys(), f"Symbol {symbols} not found in symbol_mapping"


def check_coin_api_config(filepath):
    with open(filepath, 'r') as f:
        config = hjson.load(f)

    ##
    csv_file_path = os.path.join(os.path.dirname(filepath), "shm_tradefi_symbols_indx.csv")
    shm_df = get_shm_csv_file(csv_file_path)

    ##
    for exchange, exchange_config in config.items():
        assert exchange in ["okx", "binance"], f"Exchange {exchange} not found in config"
        assert "symbols" in exchange_config, f"Symbols not found in {exchange} config"
        assert "symbol_mapping" in exchange_config, f"Symbol mapping not found in {exchange} config"
        for symbols in exchange_config["symbols"]:
            assert symbols in exchange_config["symbol_mapping"].keys(), f"Symbol {symbols} not found in symbol_mapping"

        for values in exchange_config["symbol_mapping"].values():
            assert values in shm_df["Symbol"].values, f"Symbol {values} not found in shm_tradefi_symbols_indx.csv"
            
