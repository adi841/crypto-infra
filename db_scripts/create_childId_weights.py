import pandas as pd
import datetime as dt
from tqdm import tqdm
import argparse

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

parser = argparse.ArgumentParser()
parser.add_argument("--file", help="file_path", required=True, type=str)
parser.add_argument("--dump_path", help="dump_path", required=True, type=str)

args = parser.parse_args()

conn, cursor = connect_postgre(db_user='tsdbadmin')

base_gmv = 20_000

def get_all_submodel_parameters():
    query_ = "SELECT * FROM submodel_parameters;"
    cursor.execute(query_)
    data_dict = {x['parent_trading_model']: x['model_parameters'] for x in cursor.fetchall()}
    return data_dict

def get_base_parent_id(parent_id):
    for i in range(4):
        if (parent_id - i) in submodel_parameters:
            return parent_id - i
    
    raise ValueError(f"parent_id: {parent_id} not found in `submodel_parameters` table")


##
submodel_parameters = get_all_submodel_parameters()

##
parent_child_file = pd.read_csv(args.file)

mantissa_ls = []
exponent_ls = []
for tup in tqdm(parent_child_file.itertuples()):

    base_parent_id = get_base_parent_id(tup.parent_id)
    params = submodel_parameters[base_parent_id]

    if params["agg_time"] == "5T":
        weight = 90/base_gmv
        mantissa = int(weight * (10 ** 6))
        exponent = -6
    
    elif params["agg_time"] in ["15T", "30T", "60T", "120T", "240T", "480T", "720T", "1440T"]:
        weight = 250/base_gmv
        mantissa = int(weight * (10 ** 6))
        exponent = -6
    
    else:
        raise ValueError(f"Unknown agg_time: {params['agg_time']}")
    
    ##
    assert mantissa > 1, "Mantissa is less than 1"
    assert int(mantissa) == mantissa, "Mantissa is not an integer"

    mantissa_ls.append(mantissa)
    exponent_ls.append(exponent)

##
parent_child_file["mantissa"] = mantissa_ls
parent_child_file["exponent"] = exponent_ls
parent_child_file.to_csv(args.dump_path, index=False)

