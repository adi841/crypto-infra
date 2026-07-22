
import pandas as pd
import datetime as dt
from tqdm import tqdm
import argparse
import sys
from collections import OrderedDict
import json
import random


##
parser = argparse.ArgumentParser()
parser.add_argument("--nsplits", help="number of splits", required=True, type=int)
args = parser.parse_args()

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre


#####
conn, cur = connect_postgre(db_user='tsdbadmin')

## Select query where is_live is 1
#  40000001 | {"std": 2.0, "bb_kc": "kc", "coin1": "BTC-USDT.PERP", "coin2": "ETH-USDT.PERP", "bb_lim": 1, "market": "longmarket", "atr_max": null, "atr_min": null, "is_live": 0, "agg_time": "15T", "pft_take": null, "exec_type": 2, "long_only": 1, "stop_loss": 6, "asset_type": "pairs", "kc_atr_max": [1000000], "kc_atr_min": [0], "asset_class": "som", "bb_lookback": 1, "mean_median": "median", "kc_atr_param": 2, "sl_atr_period": 14, "strategy_name": "breakout1", "parent_stratid": 40000001, "adaptive_atr_period": 14, "market_signal_length_max": 80, "market_signal_length_min": 40}
query_ = "SELECT * FROM submodel_parameters WHERE (model_parameters->>'is_live')::int = 1"

cur.execute(query_)
data = cur.fetchall()

dict_single = {"breakout": {}, "reversal": {}}
dict_pairs = {"breakout": {}, "reversal": {}}
for row in data:
    params = row["model_parameters"]

    asset_type = params["asset_type"]
    strategy_name = params["strategy_name"]
    parent_id = row["parent_trading_model"]

    if asset_type == "single":
        key_ = params["coin"]
        if strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
            dict_single["breakout"].setdefault(key_, []).append(parent_id)
        
        elif strategy_name in ["reversal1", "reversal2", "qreversal1", "qreversal2"]:
            dict_single["reversal"].setdefault(key_, []).append(parent_id)
        
        else:
            raise ValueError(f"Unknown strategy name: {strategy_name}")
    
    elif asset_type == "pairs":
        key_ = f"{params['coin1']}_{params['coin2']}"
        if strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
            dict_pairs["breakout"].setdefault(key_, []).append(parent_id)
        
        elif strategy_name in ["reversal1", "reversal2", "qreversal1", "qreversal2"]:
            dict_pairs["reversal"].setdefault(key_, []).append(parent_id)
        
        else:
            raise ValueError(f"Unknown strategy name: {strategy_name}")
    
    else:
        raise ValueError(f"Unknown asset type: {asset_type}")


####
for key_, value in dict_single.items():
    ## Split the value into n splits
    print("\n\n")
    print(key_)
    for coin, model_ls in value.items():
        print(coin)
        n_splits = args.nsplits
        split_size = len(model_ls) // n_splits
        for i in range(n_splits):
            start_idx = i * split_size
            # For the last split, include all remaining items
            if i == n_splits - 1:
                end_idx = len(model_ls)
            else:
                end_idx = start_idx + split_size
            split_value = model_ls[start_idx:end_idx]

            ##
            print(f'"{i}": {split_value}')

##
for key_, value in dict_pairs.items():
    ## Split the value into n splits
    print("\n\n")
    print(key_)

    dict_ = OrderedDict()
    for coin, model_ls in value.items():
        print(coin)
        key_ = coin.replace("-USDT.PERP", "")
        dict_[key_] = OrderedDict()

        n_splits = args.nsplits
        split_size = len(model_ls) // n_splits
        
        dict_[key_]["model_process_dict"] = OrderedDict()
        for i in range(n_splits):
            start_idx = i * split_size
            # For the last split, include all remaining items
            if i == n_splits - 1:
                end_idx = len(model_ls)
            else:
                end_idx = start_idx + split_size
            split_value = model_ls[start_idx:end_idx]
            dict_[key_]["model_process_dict"][str(i)] = split_value

            ##
            # print(f'"{i}": {split_value}')
        
        ##
        coin1, coin2 = coin.split("_")
        dict_[key_]["coin_1"] = coin1
        dict_[key_]["coin_2"] = coin2
        dict_[key_]["socket_key"] = 7
        
    ##
    # Print with compact lists (horizontal) but indented structure
    output = json.dumps(dict_, indent=4)
    
    # Compress lists to single lines
    import re
    # Pattern to match lists that span multiple lines
    output = re.sub(r'\[\s+', '[', output)  # Remove newlines after [
    output = re.sub(r'\s+\]', ']', output)  # Remove newlines before ]
    output = re.sub(r',\s+(?=\d)', ', ', output)  # Compress number lists
    
    print(output)
    ## Dump to file
    rand_int = random.randint(100000, 999999)
    with open(f"./split_submodel_parameters_{key_}_{rand_int}.json", "w") as f:
        f.write(output)



