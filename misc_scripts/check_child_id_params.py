

##
import sys; sys.path.append("./")

from shared_codes.utils.config_utils import connect_postgre
import json
import yaml

conn, cursor = connect_postgre(db_user='tsdbadmin')

yaml_file_path = f"./db_scripts/client_state/exec_params.yaml"

def get_all_submodel_parameters():
    query_ = "SELECT * FROM submodel_parameters;"
    cursor.execute(query_)
    data_dict = {x['parent_trading_model']: x['model_parameters'] for x in cursor.fetchall()}
    return data_dict

def get_coin_shorthand_mapping():
    map_ = {
        "BTC-USDT.PERP": "BTC",
        "ETH-USDT.PERP": "ETH",
        "SOL-USDT.PERP": "SOL",
        "DOGE-USDT.PERP": "DOGE",
        "XRP-USDT.PERP": "XRP",
        "ADA-USDT.PERP": "ADA",
        "LINK-USDT.PERP": "LINK",
        "BNB-USDT.PERP": "BNB",
        "AAVE-USDT.PERP": "AAVE",
        "AVAX-USDT.PERP": "AVAX",
    }
    return map_

def get_child_id_params_mapping():
    query_ = "SELECT * FROM child_id_params;"
    cursor.execute(query_)
    data = cursor.fetchall()
    mapping = {}
    for row in data:
        mapping[row['parent_trading_model']] = row
    
    return mapping

##
submodel_params = get_all_submodel_parameters()
coin_shorthand_mapping = get_coin_shorthand_mapping()
child_id_params_mapping = get_child_id_params_mapping()


def get_base_parent_id(parent_id):
    for i in range(4):
        if (parent_id - i) in submodel_params:
            return parent_id - i
    
    raise ValueError(f"Base parent ID not found for {parent_id}")
    

## Read yaml file
with open(yaml_file_path, "r") as f:
    all_params = yaml.safe_load(f)
    all_params = all_params["EXEC_PARAMS"]["VAISAKHA_SOM"]

##
for parent_id, data in child_id_params_mapping.items():
    base_parent_id = get_base_parent_id(parent_id)
    coin1, coin2 = submodel_params[base_parent_id]["coin1"], submodel_params[base_parent_id]["coin2"]
    coin1_shorthand, coin2_shorthand = coin_shorthand_mapping[coin1], coin_shorthand_mapping[coin2]
    match_key = f"{coin1_shorthand}_{coin2_shorthand}_{submodel_params[base_parent_id]['agg_time']}"

    ## Matching
    assert all_params[data["init_algo_regular_hours"]]["order_name"].startswith(match_key), f"Order name {all_params[data['init_algo_regular_hours']]['order_name']} does not match with {match_key}"
    assert all_params[data["init_algo_off_hours"]]["order_name"].startswith(match_key), f"Order name {all_params[data['init_algo_off_hours']]['order_name']} does not match with {match_key}"
    assert all_params[data["init_2nd_entry_execution_algo"]]["order_name"].startswith(match_key), f"Order name {all_params[data['init_2nd_entry_execution_algo']]['order_name']} does not match with {match_key}"
    assert all_params[data["pft_take_execution_algo"]]["order_name"].startswith(match_key), f"Order name {all_params[data['pft_take_execution_algo']]['order_name']} does not match with {match_key}"
    assert all_params[data["stop_loss_execution_algo"]]["order_name"].startswith(match_key), f"Order name {all_params[data['stop_loss_execution_algo']]['order_name']} does not match with {match_key}"
    assert all_params[data["exit_execution_algo"]]["order_name"].startswith(match_key), f"Order name {all_params[data['exit_execution_algo']]['order_name']} does not match with {match_key}"

    
    

