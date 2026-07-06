import hjson
import re
import pandas as pd
import os
from .utils import print_red, check_input_num


def base_symbol_check(symbol):
    # 1. Check for any whitespace
    if re.search(r'\s', symbol):
        raise ValueError(f"Symbol '{symbol}' contains whitespace.")

    # 2. Check for any special characters by allowing only alphanumerics.
    # This will catch characters such as '-', '_', '/', etc.
    if re.search(r'[^A-Za-z0-9]', symbol) and "PERP" not in symbol:
        raise ValueError(f"Symbol '{symbol}' contains special characters.")


def validate_symbol_shm_indx(symbol):
    base_symbol_check(symbol)

    if not re.search(r'[5]$', symbol) and "PERP" not in symbol:
        raise ValueError(f"Symbol '{symbol}' does not end with 5")
    
    return True


def validate_symbol_tradefi(symbol):
    base_symbol_check(symbol)

    # 1. Check if it ends with digit
    if re.search(r'[0-9]$', symbol):
        raise ValueError(f"Symbol '{symbol}' end with digit")


def shm_tradefi_symbols_indx(filepath, branch):
    ## `tradefi_symbol_info.hjson` checks
    dir_path = os.path.dirname(filepath)
    tradefi_sym_filepath = os.path.join(dir_path, "tradefi_symbol_info.hjson")
    phalguna_mangal_config_filepath = os.path.join(dir_path, "phalguna_mangal_config.hjson")

    with open(tradefi_sym_filepath, 'r') as f:
        config = hjson.load(f)
        subscribe_symbols = config['subscribe_symbols']
        atr_regression_parameters = config['atr_regression_parameters']

    ##
    df = pd.read_csv(filepath)
    df = df[~df["Symbol"].isna()]

    ## Symbol column check
    assert len(df["Symbol"].tolist()) == len(set(df["Symbol"].tolist())), "Symbols are not unique"
    check_set = set()
    for sym in df["Symbol"].values:
        if len(str(sym).split("_")) == 1:
            validate_symbol_shm_indx(sym)
            try:
                assert sym[:-2] in subscribe_symbols, f"{sym[:-2]} not found in the `subscribe_symbols`"
            except AssertionError:
                # assert sym[:-3] in subscribe_symbols, f"{sym[:-3]} not found in the `subscribe_symbols`"
                if sym[:-3] not in check_set:
                    print_red(f"{sym[:-3]} not found in the `subscribe_symbols`")
                    check_set.add(sym[:-3])

        else:
            sym1, sym2 = sym.split("_")
            validate_symbol_shm_indx(sym1)
            validate_symbol_shm_indx(sym2)

            # assert sym1[:-2] in subscribe_symbols, f"{sym1[:-2]} not found in the `subscribe_symbols`"
            # assert sym2[:-2] in subscribe_symbols, f"{sym2[:-2]} not found in the `subscribe_symbols`"
            if sym1[:-2] not in subscribe_symbols and sym1[:-2] not in check_set:
                print_red(f"{sym1[:-2]} not found in the `subscribe_symbols`")
                check_set.add(sym1[:-2])

            if sym2[:-2] not in subscribe_symbols and sym2[:-2] not in check_set:
                print_red(f"{sym2[:-2]} not found in the `subscribe_symbols`")
                check_set.add(sym2[:-2])

            # assert pair_sym in atr_regression_parameters, f"{pair_sym} not found in the `atr_regression_parameters`"
            pair_sym = f"{sym1[:-2]}_{sym2[:-2]}"
            if pair_sym in atr_regression_parameters and pair_sym not in check_set:
                print_red(f"{pair_sym} not found in the `atr_regression_parameters`")
                check_set.add(pair_sym)

    ## `global_settings.hjson` checks
    with open(phalguna_mangal_config_filepath, 'r') as f:
        config = hjson.load(f)
        data_config = config['data_config']

    ##
    assert df["SharedMemIndex"].max() < (data_config["shm_config"]["l2_trade"]["num_instruments"] - 10), "Shared memory index is not correct"
    assert df["SharedMemIndex"].max() < (data_config["shm_config"]["instrument_status"]["num_instruments"] - 10), "Shared memory index is not correct"

    check_input_num()


def checks_tradefi_symbols_info(filepath):
    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        subscribe_symbols = config['subscribe_symbols']
        atr_regression_parameters = config['atr_regression_parameters']
    
    ##
    for sym in subscribe_symbols:
        validate_symbol_tradefi(sym)
    
    ##
    regression_time_duration = ["5", "10", "20", "30", "60", "120", "240"]
    check_set = set()
    for sym, reg_params in atr_regression_parameters.items():
        for duration in regression_time_duration:
            assert duration in reg_params.keys(), f"{duration} not found in the {sym} regression parameters"

            ##
            if len(sym.split("_")) == 1:
                # assert sym in subscribe_symbols, f"{sym} not found in the symbols"
                if sym not in subscribe_symbols and sym not in check_set:
                    print_red(f"{sym} not found in the subscribe_symbols list")
                    check_set.add(sym)
            else:
                sym1, sym2 = sym.split("_")
                pair_str = f"{sym1}_{sym2}"
                if sym1 not in subscribe_symbols and sym2 not in subscribe_symbols and pair_str not in check_set:
                    print_red(f"{pair_str} not found in the subscribe_symbols list")
                    check_set.add(pair_str)
                # assert sym1 in subscribe_symbols, f"{sym1} not found in the symbols"
                # assert sym2 in subscribe_symbols, f"{sym2} not found in the symbols"

            ##
            assert reg_params[duration]["c"] <= 0.1, "ATR regression c is not correct"
            assert reg_params[duration]["m"] <= 2, "ATR regression m is not correct"
            assert reg_params[duration]["min_bps"] >= 0.000, "ATR regression min_bps is not correct"
            assert reg_params[duration]["max_bps"] <= 0.02, "ATR regression max_bps is not correct"

    ##
    assert len(subscribe_symbols) == len(set(subscribe_symbols)), "Symbols are not unique"

    ##
    config["days_to_expiry"] == 21, "Days to expiry is not correct"
    config["decay_terminal_value"] == 0.1, "Days to expiry is not correct"

    check_input_num() 