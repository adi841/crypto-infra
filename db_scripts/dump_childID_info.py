import pandas as pd
import psycopg2
import psycopg2.extras as psycopg2_e
import json
from tqdm import tqdm
import argparse
from os.path import dirname, abspath
import sys

import warnings
warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser()
parser.add_argument("--file", help="file_path", required=True, type=str)
parser.add_argument("--current_state", help="current state", required=True, type=str, choices=['start', 'stop'])
parser.add_argument("--insert_type", help="insert type", required=True, type=str, choices=['update', 'insert'])

"""
Insert type:
    - update: update the existing child_id_info with the new data
    - insert: insert the new data into child_id_info. If the data already exists, error will be raised

Sample Input:
indx,parent_id,child_id,client_name,asset_class
0,70000069,700069,phalguna,mangal
1,70000070,700070,phalguna,mangal
2,70000071,700071,phalguna,mangal
3,70000072,700072,phalguna,mangal    
"""

# RUN DIR: /home/ubuntu/crypto-infra
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_childID_info.py --current_state start/stop  --file /home/ubuntu/crypto-infra/Parent_child_mapping.csv
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_childID_info.py --current_state start/stop  --file /home/ubuntu/crypto-infra/Parent_child_mapping.csv 

args = parser.parse_args()
import sys; sys.path.append("../")

from shared_codes.utils.config_utils import get_db_params

###
db_params = get_db_params()

conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host, port=db_params.port, database=db_params.database)
cursor = conn.cursor(cursor_factory=psycopg2_e.RealDictCursor)


query_ = "select * from clients;"
cursor.execute(query_)
data_clients = cursor.fetchall()

# {(client_name, asset_class): client_id}
client_id_mapp = {(x['name'], x['asset_class']): x['client_id'] for x in data_clients}

## DATA CHILD MAPPING
query_ = "select * from child_id_info;"
df_child_mapping = pd.read_sql(query_, conn).set_index("child_trading_model")

##
df = pd.read_csv(args.file, index_col=0)
df['client_id'] = df.apply(lambda x: client_id_mapp[(x['client_name'], x['asset_class'])], axis=1)
df = df.drop(columns=['client_name', 'asset_class'])
df = df.rename(columns={x:x.lower() for x in df.columns})

## check between df and df_child_mapping
overlap_child_mapping = [x for x in df['child_id'].tolist() if x in df_child_mapping.index.tolist()]

# assert len(overlap_child_mapping) == 0, f"Overlap in child_id_info: {overlap_child_mapping}"
print(f"Overlap in child_id_info: {overlap_child_mapping}") if len(overlap_child_mapping) > 0 else None
inp = input("Do you want to continue? (y/n): ")
if inp.lower() != 'y':
    print("Exiting...")
    sys.exit(0)

for tup in tqdm(df.itertuples()):
    if args.insert_type == 'update':
        query_ = """
        INSERT INTO child_id_info (parent_trading_model, child_trading_model, client_id, current_state)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (parent_trading_model, child_trading_model)
        DO UPDATE SET client_id = EXCLUDED.client_id, current_state = EXCLUDED.current_state
        """
    elif args.insert_type == 'insert':
        query_ = """
        INSERT INTO child_id_info (parent_trading_model, child_trading_model, client_id, current_state)
        VALUES (%s, %s, %s, %s)
    """
    else:
        raise ValueError("Invalid insert_type. Choose either 'update' or 'insert'.")

    cursor.execute(query_, (tup.parent_id, tup.child_id, tup.client_id, args.current_state))

print("Child ID mapping dumped")
conn.commit()

##
conn.close()
cursor.close()
