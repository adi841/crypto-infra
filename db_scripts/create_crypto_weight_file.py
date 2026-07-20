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
import math

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

##
parser = argparse.ArgumentParser()
parser.add_argument("--parent_child_file", help="output_file. Output from `create_parent_child_csv.py`", required=True, type=str)
parser.add_argument("--crypto_weight_file", help="Parent Id wise weight file", required=True, type=str)
parser.add_argument("--output_file", help="Output file for child trading model weights", required=True, type=str)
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

submodel_parameters = {}
for row in data:
    parent_trading_model = row["parent_trading_model"]
    model_params = row["model_parameters"]
    submodel_parameters[parent_trading_model] = model_params


def get_base_parent_id(parent_trading_model, submodel_parameters):
    for i in range(4):
        if (parent_trading_model - i) in submodel_parameters:
            return parent_trading_model - i
    
    raise ValueError(f"parent_trading_model: {parent_trading_model} not found in `submodel_parameters` table")

##
weight_df = pd.read_csv(args.crypto_weight_file, index_col=0)
parent_child_df = pd.read_csv(args.parent_child_file, index_col=0)
parent_child_df["base_parent_id"] = parent_child_df["parent_id"].apply(lambda x: get_base_parent_id(x, submodel_parameters))

##
rows = []
for tup in weight_df.itertuples():
    ##
    base_parent_id = tup.parent_stratid
    weight = tup.Allocation
    all_child_ids = parent_child_df[parent_child_df["base_parent_id"] == base_parent_id]["child_id"].tolist()

    ##
    exponent = -9
    mantissa = int(math.pow(10, abs(exponent)) * weight)

    assert mantissa > 1, "Mantissa is less than 1"
    assert int(mantissa) == mantissa, "Mantissa is not an integer"

    ##
    for child_id in all_child_ids:
        rows.append({"child_id": child_id, "mantissa": mantissa, "exponent": exponent})

##
final_df = pd.DataFrame(rows)
final_df = final_df.sort_values(by="child_id")
final_df.to_csv(args.output_file, index=False)

