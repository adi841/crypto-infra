"""
Creating Parent Child CSV File for a given client_id.
    - Parent ID:
    - Child ID

For Single Asset Breakout:
    - Parent ID:
    - Child ID

For Single Asset Reversal:
    - Parent ID and (Parent ID + 1)
    - Child ID and (Child ID + 1)

For Pair Breakout:
    - Parent ID and (Parent ID + 1)
    - Child ID and (Child ID + 1)

For Pair Reversal:
    - Parent ID and (Parent ID + 1, 2, 3)
    - Child ID and (Child ID + 1, 2, 3)
"""

import pandas as pd
import argparse

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

##
parser = argparse.ArgumentParser()
parser.add_argument("--client_id", help="client_id", required=True, type=int)
parser.add_argument("--output_file", help="output_file", required=True, type=str)
args = parser.parse_args()

"""
python create_parent_child_csv.py --client_id 2 --output_file ./parent_child_base.csv
"""

##
conn, cur = connect_postgre(db_user='tsdbadmin')

##
query = f"""
    SELECT * 
    FROM submodel_parameters;
"""
cur.execute(query)
data = cur.fetchall()

def get_base_parent_child_id(client_id, strategy_name, asset_type):
    if client_id == 1:
        ## magha/som new sleeves: band N*10^7+k -> child N*10^5+k
        if strategy_name == "directional_momentum":
            if asset_type == "single":
                parent_id = 10000001
                child_id = 100001

            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")

        elif strategy_name == "pair_relative_value":
            if asset_type == "pairs":
                parent_id = 30000001
                child_id = 300001

            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")

        elif strategy_name == "pair_momentum":
            if asset_type == "pairs":
                parent_id = 40000001
                child_id = 400001

            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")

        elif strategy_name == "pair_lead_lag":
            if asset_type == "pairs":
                parent_id = 50000001
                child_id = 500001

            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")

        else:
            raise ValueError(f"Invalid strategy_name: {strategy_name}")

    elif client_id == 2:
        if strategy_name in ["reversal1", "reversal2", "reversal3"]:
            if asset_type == "pairs":
                parent_id = 80000001
                child_id = 800001
            
            elif asset_type == "single":
                parent_id = 70000001
                child_id = 700001
            
            elif asset_type in ['qreversal1', 'qreversal2']:
                parent_id = 110000001
                child_id = 1100001
            
            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
        
        elif strategy_name in ["breakout"]:
            if asset_type == "pairs":
                parent_id = 90000001
                child_id = 900001
            
            elif asset_type == "single":
                parent_id = 60000001
                child_id = 600001
            
            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
                    
        else:
            raise ValueError(f"Invalid strategy_name: {strategy_name}")
    
    elif client_id == 3:
        pass
    
    elif client_id == 4:
        if strategy_name in ["reversal1", "reversal2", "reversal3"]:
            if asset_type == "pairs":
                parent_id = 30000001
                child_id = 300001
            
            elif asset_type == "single":
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
                        
            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
        
        elif strategy_name in ['qreversal1', 'qreversal2']:
            if asset_type == "pairs":                
                parent_id = 30000001
                child_id = 300001
            
            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
        
        elif strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
            if asset_type == "pairs":
                parent_id = 40000001
                child_id = 400001
            
            elif asset_type == "single":
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
            
            else:
                raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
                    
        else:
            raise ValueError(f"Invalid strategy_name: {strategy_name}")
        
    
    else:
        raise ValueError(f"Invalid client_id: {client_id}")

    return parent_id, child_id

def get_parent_child_ids(parent_trading_model, model_params, client_id, parent_child_dict):
    strategy_name = model_params["strategy_name"]
    asset_type = model_params["asset_type"]

    if strategy_name in ["reversal1", "reversal2", "reversal3", "qreversal1", "qreversal2"]:
        if asset_type == "single":
            base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
            num_parent_ids = 2
        
        elif asset_type == "pairs":
            base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
            num_parent_ids = 4
        
        else:
            raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")
    
    elif strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
        if asset_type == "single":
            base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
            num_parent_ids = 1
        
        elif asset_type == "pairs":
            base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
            num_parent_ids = 2
        
        else:
            raise ValueError(f"Invalid asset_type: {asset_type} for strategy_name: {strategy_name}")

    ## New sleeves: one child row per RESERVED parent slot (house stride convention).
    ## directional_momentum: LONG/SHORT are each their own base row -> 1 id per row.
    ## 2-entry pairs (pair_relative_value): 4 ids per cell (+1/+3 leg-2, +2 tranche-2).
    ## single-entry pairs (pair_momentum, pair_lead_lag): 2 ids per cell (+1 leg-2).
    elif strategy_name == "directional_momentum":
        base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
        num_parent_ids = 1

    elif strategy_name == "pair_relative_value":
        base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
        num_parent_ids = 4

    elif strategy_name in ["pair_momentum", "pair_lead_lag"]:
        base_parent_id, base_child_id = get_base_parent_child_id(client_id, strategy_name, asset_type)
        num_parent_ids = 2

    else:
        raise ValueError(f"Invalid strategy_name: {strategy_name}")

    ##
    for i in range(num_parent_ids):
        parent_id = parent_trading_model + i
        child_id = base_child_id + (parent_id - base_parent_id)
        parent_child_dict[parent_id] = child_id
    
    return parent_child_dict
            


parent_child_dict = {}
for row in data:
    parent_trading_model = row["parent_trading_model"]
    model_params = row["model_parameters"]

    ##
    parent_child_dict = get_parent_child_ids(parent_trading_model, model_params, args.client_id, parent_child_dict)

##
df = pd.DataFrame.from_dict(parent_child_dict, orient='index', columns=['child_id'])
df = df.reset_index().rename(columns={'index': 'parent_id'})
df = df.sort_values(by='parent_id').reset_index(drop=True)

if args.client_id == 1:
    df["client_name"] = "magha"
    df["asset_class"] = "som"

elif args.client_id == 2:
    df["client_name"] = "phalguna"
    df["asset_class"] = "mangal"

elif args.client_id == 3:
    df["client_name"] = "chaitra"
    df["asset_class"] = "som"

elif args.client_id == 4:
    df["client_name"] = "vaisakha"
    df["asset_class"] = "som"

else:
    raise ValueError(f"Invalid client_id: {args.client_id}")

df.to_csv(args.output_file)

##
conn.close(); cur.close()

