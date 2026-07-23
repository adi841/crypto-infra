
import os
import datetime as dt
import json
import hjson
import psycopg2
import psycopg2.extras as extras
import yaml

from db_utils import print_red, print_green
from common_tables import CLIENT_ID_TABLE

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import get_db_params

##
with open("client_state/exec_params.yaml", "r") as f:
    all_params = yaml.safe_load(f)
    all_params = all_params["EXEC_PARAMS"]["VAISAKHA_SOM"]

with open("../dump_files/vaisakha_som_execution_params.hjson", "r") as f:
    execution_params = hjson.load(f)

## Validate execution params
for key, item in all_params.items():
    order_name = item["order_name"]
    usdt_count = order_name.count("USDT")
    assert (order_name in execution_params["mleg"]), f"Order name {order_name} not found in mleg or sleg execution params"
    # if usdt_count == 2:
    #     assert order_name in execution_params["mleg"].keys(), f"Order name {order_name} not found in mleg execution params"

    # elif usdt_count == 1:
    #     assert order_name in execution_params["sleg"].keys(), f"Order name {order_name} not found in sleg execution params"
    
    # else:
    #     raise ValueError(f"Invalid USDT count {usdt_count} in order name {order_name}")

#####
db_params = get_db_params()

conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host, port=db_params.port, database=db_params.database)
cursor = conn.cursor(cursor_factory=extras.RealDictCursor)

##
cursor.execute("SELECT * FROM execution_params where client_id = 4;")
exec_params_data = cursor.fetchall()

for _, expected_data in all_params.items():
    ## getting rows with the client_id and id
    fetched_data = [d for d in exec_params_data if d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id']]
    if len(fetched_data) == 0:
        print_green(f"++ {expected_data}")
        continue


## UPDATE THE EXECUTION PARAMS
cursor.execute("TRUNCATE TABLE execution_params;")
conn.commit()

##
for _, data in all_params.items():
    for key, value in data.items():
        if key in ['client_id', 'id']:
            continue
        
        cursor.execute("INSERT INTO execution_params (client_id, id, parameter_name, parameter_value) VALUES (%s, %s, %s, %s)", (data['client_id'], data['id'], key, value))
        conn.commit()


