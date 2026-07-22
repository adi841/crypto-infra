import pandas as pd
import datetime as dt
from tqdm import tqdm
import argparse

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

parser = argparse.ArgumentParser()
parser.add_argument("--file", help="file_path", required=True, type=str)
parser.add_argument("--update_type", choices=['weight', 'quantity'], help="update type", required=True, type=str)
args = parser.parse_args()

conn, cur = connect_postgre(db_user='tsdbadmin')

##
df = pd.read_csv(args.file)
df = df.rename(columns={x: x.lower() for x in df.columns})

ts_now = dt.datetime.utcnow().replace(microsecond=0, second=0)
weight_sum = 0
for tup in tqdm(df.itertuples()):

    if args.update_type == "weight":
        weight = tup.mantissa * (10 ** tup.exponent)
        assert weight < 1, "Weight is greater than 1"
        
        weight_sum += weight
        cur.execute("INSERT INTO model_weight (timestamp, child_trading_model, weight_mantissa, weight_exponent) VALUES (%s, %s, %s, %s)", (ts_now, tup.child_id, tup.mantissa, tup.exponent))
    
    elif args.update_type == "quantity":
        assert tup.quantity >= 0, f"Quantity is less than 0: {tup.quantity}"
        
        ##
        cur.execute("INSERT INTO model_weight (timestamp, child_trading_model, quantity) VALUES (%s, %s, %s)", (ts_now, tup.child_id, tup.quantity))

    else:
        raise NotImplementedError

#
conn.commit()
if args.update_type == 'weight':
    print("Weight sum", weight_sum)

##
cur.close()
conn.close()