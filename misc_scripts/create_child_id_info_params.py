
import yaml
import json
from pathlib import Path

all_coin_pairs = [
    "BTC-USDT.PERP_ETH-USDT.PERP",
    "BTC-USDT.PERP_BNB-USDT.PERP",
    "BTC-USDT.PERP_AAVE-USDT.PERP",
    "BTC-USDT.PERP_SOL-USDT.PERP",
    "BTC-USDT.PERP_AVAX-USDT.PERP",
    "BTC-USDT.PERP_LINK-USDT.PERP",
    "BTC-USDT.PERP_XRP-USDT.PERP",
    "BTC-USDT.PERP_ADA-USDT.PERP",
    "BTC-USDT.PERP_DOGE-USDT.PERP",
    "ETH-USDT.PERP_BNB-USDT.PERP",
    "ETH-USDT.PERP_AAVE-USDT.PERP",
    "ETH-USDT.PERP_SOL-USDT.PERP",
    "ETH-USDT.PERP_AVAX-USDT.PERP",
    "ETH-USDT.PERP_LINK-USDT.PERP",
    "ETH-USDT.PERP_XRP-USDT.PERP",
    "ETH-USDT.PERP_ADA-USDT.PERP",
    "ETH-USDT.PERP_DOGE-USDT.PERP",
    "BNB-USDT.PERP_AAVE-USDT.PERP",
    "BNB-USDT.PERP_SOL-USDT.PERP",
    "BNB-USDT.PERP_AVAX-USDT.PERP",
    "BNB-USDT.PERP_LINK-USDT.PERP",
    "BNB-USDT.PERP_XRP-USDT.PERP",
    "BNB-USDT.PERP_ADA-USDT.PERP",
    "BNB-USDT.PERP_DOGE-USDT.PERP",
    "AAVE-USDT.PERP_SOL-USDT.PERP",
    "AAVE-USDT.PERP_AVAX-USDT.PERP",
    "AAVE-USDT.PERP_LINK-USDT.PERP",
    "AAVE-USDT.PERP_XRP-USDT.PERP",
    "AAVE-USDT.PERP_ADA-USDT.PERP",
    "AAVE-USDT.PERP_DOGE-USDT.PERP",
    "SOL-USDT.PERP_AVAX-USDT.PERP",
    "SOL-USDT.PERP_LINK-USDT.PERP",
    "SOL-USDT.PERP_XRP-USDT.PERP",
    "SOL-USDT.PERP_ADA-USDT.PERP",
    "SOL-USDT.PERP_DOGE-USDT.PERP",
    "AVAX-USDT.PERP_LINK-USDT.PERP",
    "AVAX-USDT.PERP_XRP-USDT.PERP",
    "AVAX-USDT.PERP_ADA-USDT.PERP",
    "AVAX-USDT.PERP_DOGE-USDT.PERP",
    "LINK-USDT.PERP_XRP-USDT.PERP",
    "LINK-USDT.PERP_ADA-USDT.PERP",
    "LINK-USDT.PERP_DOGE-USDT.PERP",
    "XRP-USDT.PERP_ADA-USDT.PERP",
    "XRP-USDT.PERP_DOGE-USDT.PERP",
    "ADA-USDT.PERP_DOGE-USDT.PERP",
]

strategies = [
    ("5T", 1),  # long
    ("5T", 0),  # short
    ("15T", 1),                        # long
    ("15T", 0),                        # short
    ("30T", 1),                        # long
    ("30T", 0),                        # short
    ("60T", 1),                        # long
    ("60T", 0),                        # short
    ("120T", 1),                        # long
    ("120T", 0),                        # short
    ("240T", 1),                        # long
    ("240T", 0),                        # short
    ("480T", 1),                        # long
    ("480T", 0),                        # short
    ("720T", 1),                        # long
    ("720T", 0),                        # short
    ("1440T", 1),                        # long
    ("1440T", 0),                        # short
]

result = {}
id_counter = 1

# Build order_name -> id map from exec_params.yaml (VAISAKHA_SOM, client_id 4)
exec_params_path = Path("/data/crypto-infra/db_scripts/client_state/exec_params.yaml")
with exec_params_path.open("r") as f:
    exec_params_data = yaml.safe_load(f)

vaisakha = exec_params_data["EXEC_PARAMS"]["VAISAKHA_SOM"]
order_name_to_id = {}
for entry in (vaisakha).values():
    try:
        if entry.get("client_id") == 4 and "order_name" in entry and "id" in entry:
            order_name_to_id[entry["order_name"]] = entry["id"]
    except AttributeError:
        # In case an entry is not a dict; skip robustly
        continue

for coin_pair in all_coin_pairs:
    coin1, coin2 = coin_pair.split('_')
    coin1_short = coin1.split('-')[0]
    coin2_short = coin2.split('-')[0]
    for agg_time, long_only in strategies:
        side = "LONG" if long_only else "SHORT"
        order_name = f"{coin1_short}_{coin2_short}_{agg_time}_{side}"
        if order_name not in order_name_to_id:
            raise ValueError(f"Missing order_name in exec_params.yaml: {order_name}")
            
        algo_id = order_name_to_id[order_name]

        result[str(id_counter)] = {
            "filters": {
                "client_id": 4,
                "asset_type": "pairs",
                "agg_time": agg_time,
                "long_only": long_only,
                "coin1": coin1,
                "coin2": coin2
            },
            "parameters": {
                "client_id": 4,
                "init_algo_regular_hours": algo_id,
                "init_algo_off_hours": algo_id,
                "init_2nd_entry_execution_algo": algo_id,
                "pft_take_execution_algo": algo_id,
                "stop_loss_execution_algo": algo_id,
                "exit_execution_algo": algo_id,
                "use_table_symbol": False,
                "destination": None,
                "exchange": "OKX",
                "account": "OKX_Prod2"
            }
        }
        id_counter += 1

with open('parameters.json', 'w') as file:
    json.dump(result, file, indent=2, sort_keys=False)