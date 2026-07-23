
import os
import datetime as dt
import json
import hjson
import psycopg2
import psycopg2.extras as extras
import random
import yaml

from db_utils import print_red, print_green
from common_tables import CLIENT_ID_TABLE

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import get_db_params

## AARGO STATE
# TABLES TO CHECK:
#     1. clients
#     2. execution_params
#     3. symbol_info

class phalguna_checks(object):
    
    @staticmethod
    def check_int(val):
        return float(val) == int(float(val))
    
    @staticmethod
    def check_float(val):
        try:
            float(val)
            return True
        except ValueError:
            return False

    @staticmethod
    def base_checks(dict_):
        assert "max_timeout" in dict_, "The max_timeout is not present in the dictionary"
        assert "max_mvnt" in dict_, "The max_mvnt is not present in the dictionary"
        assert "order_type" in dict_, "The order_type is not present in the dictionary"
        
        assert phalguna_checks.check_float(dict_["max_timeout"]), "The max_timeout is not a float"
        assert phalguna_checks.check_float(dict_["max_mvnt"]), "The max_mvnt is not a float"

    @staticmethod
    def market_order_checks(dict_):
        pass

    @staticmethod
    def twap_order_checks(dict_):
        assert 600 >= dict_["interval_sec"] > 0, "The interval_sec is not a positive number"

    @staticmethod
    def time_duration_ticks_away_checks(dict_):
        assert 600 >= dict_["interval_sec"] > 0, "The interval_sec is not a positive number"
        assert dict_["limit_price_type"] in [3, 6, 7], "The limit_price_type is not valid"
        assert phalguna_checks.check_int(dict_["limit_ticks_away"]), "The limit_ticks_away is not an integer"
        assert 10 >= dict_["limit_ticks_away"] > 0, "The limit_ticks_away is not a positive number"
        assert dict_["max_timeout"] <= dict_["duration"], "The duration is not greater than max_timeout + 2"
        assert dict_["duration"] >= dict_["interval_sec"], "The duration is not equal to interval"

    @staticmethod
    def time_duration_bps_away_checks(dict_):
        assert 600 >= dict_["interval_sec"] > 0, "The interval_sec is not a positive number"
        assert dict_["limit_price_type"] in [3, 6, 7], "The limit_price_type is not valid"
        assert phalguna_checks.check_float(dict_["limit_bps_away"]), "The limit_bps_away is not a float"
        assert 0.0005 >= dict_["limit_bps_away"] > 0, "The limit_bps_away is not a positive number"
        assert dict_["max_timeout"] <= dict_["duration"], "The duration is not greater than max_timeout + 2"
        assert dict_["duration"] >= dict_["interval_sec"], "The duration is not equal to interval"

    @staticmethod
    def limit_order_ticks_away_checks(dict_):
        assert phalguna_checks.check_int(dict_["limit_ticks_away"]), "The limit_ticks_away is not an integer"
        assert 10 >= dict_["limit_ticks_away"] >= 0, "The limit_ticks_away is not a positive number"

    @staticmethod
    def limit_order_bps_away_checks(dict_):
        assert phalguna_checks.check_float(dict_["limit_bps_away"]), "The limit_bps_away is not a float"
        assert 0.0005 >= dict_["limit_bps_away"] >= 0, "The limit_bps_away is not a positive number"

    @staticmethod
    def custom_exec_common_checks(dict_):
        assert 300 >= dict_["chunk_seconds"] > 10, "The chunk_seconds is not a positive number"
        assert phalguna_checks.check_float(dict_["max_mvnt"]), "The max_mvnt is not a float"
        assert 0.5 >= dict_["max_mvnt"] > 0, "The max_mvnt is not a positive number"
        assert 600 >= dict_["max_timeout"] > 10, "The max_timeout is not a positive number"
        assert 120 > dict_["max_timeout_order_update_interval"] > 0, "The max_timeout_order_update_interval is not a positive number"
        assert 120 > dict_["max_timeout_end_duration"] > 0, "The max_timeout_end_duration is not a positive number"

        ##
        assert dict_["max_timeout"] >= dict_["chunk_seconds"], "The max_timeout is not greater than chunk_seconds"
        assert dict_["max_timeout_end_duration"] >  dict_["max_timeout_order_update_interval"], "The max_timeout_end_duration is not greater than max_timeout_order_update_interval"


    @staticmethod
    def custom_execution_1_checks(dict_):
        phalguna_checks.custom_exec_common_checks(dict_)
        assert dict_["aggression"] in [0,1,2], "The aggression is not valid"

    @staticmethod
    def pairs_init_exec_1_checks(dict_):
        phalguna_checks.custom_exec_common_checks(dict_)
        assert dict_["leg1_aggression"] in [0,1,2], "The leg1_aggression is not valid"
        assert dict_["leg2_aggression"] in [0,1,2], "The leg2_aggression is not valid"

    @staticmethod
    def init_params(param_dict):
        INIT_ORDER_TYPES = {
            "twap_order", 
            "market_order", 
            "time_duration_ticks_away", 
            "time_duration_bps_away", 
            "limit_order_ticks_away",
            "limit_order_bps_away", 
            "custom_execution_1", 
            "pairs_init_exec_1"
        }

        if not isinstance(param_dict, dict):
            raise Exception("The input parameter is not a dictionary")
        
        for _, value in param_dict.items():
            phalguna_checks.base_checks(value)
            assert phalguna_checks.check_int(value["client_id"]), "The client_id is not an integer"
            assert phalguna_checks.check_int(value["id"]), "The id is not an integer"
            assert 300 >= float(value["max_timeout"]) > 0, "The max_timeout not in range"
            assert 0.5 >= float(value["max_mvnt"]) > 0, "The max_timeout not in range"
            assert value['order_type'] in INIT_ORDER_TYPES, f"The order_type: {value['order_type']} is not valid"
            
            ##
            getattr(phalguna_checks, f"{value['order_type']}_checks")(value)
    
    @staticmethod
    def init_exec_2_checks(param_dict):
        INIT_ORDER_TYPES = {
            "limit_order_ticks_away"
        }

        if not isinstance(param_dict, dict):
            raise Exception("The input parameter is not a dictionary")
        
        for _, value in param_dict.items():
            phalguna_checks.base_checks(value)
            assert phalguna_checks.check_int(value["client_id"]), "The client_id is not an integer"
            assert phalguna_checks.check_int(value["id"]), "The id is not an integer"
            assert 1e10 >= float(value["max_timeout"]) > 1555000, "The max_timeout not in range"
            assert 0.5 >= float(value["max_mvnt"]) > 0, "The max_timeout not in range"
            assert value['order_type'] in INIT_ORDER_TYPES, f"The order_type: {value['order_type']} is not valid"
            
            ##
            getattr(phalguna_checks, f"{value['order_type']}_checks")(value)
    

    @staticmethod
    def pft_sl_params(param_dict, type_):
            PB_SL_ORDER_TYPES = {
                "limit_order",
                "stop_order",
                "pairs_pft_take_1", 
                "pairs_stop_loss_1"
            }

            if not isinstance(param_dict, dict):
                raise Exception("The input parameter is not a dictionary")
            
            for _, value in param_dict.items():
                phalguna_checks.base_checks(value)
                assert phalguna_checks.check_int(value["client_id"]), "The client_id is not an integer"
                assert phalguna_checks.check_int(value["id"]), "The id is not an integer"
    
                assert value['order_type'] in PB_SL_ORDER_TYPES, f"The order_type: {value['order_type']} is not valid"

                if value['order_type'] == "stop_order":
                    assert 0.0001 >= value["max_mvnt"] >= 0, "The max_mvnt is not a positive number"

                elif value['order_type'] == "pairs_pft_take_1":
                    phalguna_checks.pairs_pft_take_1_checks(value)
                
                elif value['order_type'] == "pairs_stop_loss_1":
                    phalguna_checks.pft_stop_loss_1_checks(value)
                
                elif value['order_type'] == "limit_order":
                    pass
                
                else:
                    raise Exception(f"The type: {value['order_type']} is not valid")
    
    @staticmethod
    def pairs_pft_take_1_checks(dict_):
        phalguna_checks.custom_exec_common_checks(dict_)
        assert dict_["leg1_aggression"] in [0,1,2], "The leg1_aggression is not valid"
        assert dict_["leg2_aggression"] in [0,1,2], "The leg2_aggression is not valid"
    
    @staticmethod
    def pft_stop_loss_1_checks(dict_):
        phalguna_checks.custom_exec_common_checks(dict_)
        assert dict_["leg1_aggression"] in [0,1,2], "The leg1_aggression is not valid"
        assert dict_["leg2_aggression"] in [0,1,2], "The leg2_aggression is not valid"

"""
TT TIME DURATION (LimitPriceType):
    enumID="eLtp" wireValue="3"/>
    enumID="eBid" wireValue="1"/>
    enumID="eAsk" wireValue="2"/>
    enumID="eSameSide" wireValue="6"/>
    enumID="eOppositeSide" wireValue="7"/>
"""
##
INIT_EXEC_PARAMS = {}
INIT_EXEC_2_PARAMS = {}
PFT_EXEC_PARAMS = {}
STOP_EXEC_PARAMS = {}
with open("client_state/exec_params.yaml", "r") as f:
    all_params = yaml.safe_load(f)
    all_params = all_params["EXEC_PARAMS"]["PHALGUNA_MANGAL"]

##
for key, value in all_params.items():
    assert value["client_id"] == 2, "The client_id is not 2"
    assert value["id"] == key, "The id is not the same as the key"
        
    type_ = value.pop("type")
    if type_ == "pft_take_order":
        PFT_EXEC_PARAMS[key] = value
    
    elif type_ == "init_exec":
        INIT_EXEC_PARAMS[key] = value

    elif type_ == "stop_order":
        STOP_EXEC_PARAMS[key] = value

    elif type_ == "init_exec_2":
        INIT_EXEC_2_PARAMS[key] = value

    else:
        raise Exception(f"The type: {type_} is not valid")
###
## CHECKS
phalguna_checks.init_params(INIT_EXEC_PARAMS)
phalguna_checks.init_exec_2_checks(INIT_EXEC_2_PARAMS)
phalguna_checks.pft_sl_params(PFT_EXEC_PARAMS, "pft_take_order")
phalguna_checks.pft_sl_params(STOP_EXEC_PARAMS, "stop_order")


INIT_EXEC_PARAMS.update(INIT_EXEC_2_PARAMS)

print("The checks are successful")

## CONNECT TO DB
db_params = get_db_params()

conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host, port=db_params.port, database=db_params.database)
cursor = conn.cursor(cursor_factory=extras.RealDictCursor)

## STATE CHECKS
cursor.execute("SELECT * FROM clients;")
cleint_id_data = cursor.fetchall()

# Convert fetched data to a dict for easier comparison
fetched_clients = {d['client_id']: dict(d) for d in cleint_id_data}

# Check for missing and additional clients
for row, expected_data in CLIENT_ID_TABLE.items():
    if expected_data['client_id'] not in fetched_clients:
        print_red(f"-- {expected_data}")
        raise Exception(f"Client with client_id {expected_data['client_id']} is missing")
    else:
        # Check if the fetched data matches the expected data
        if expected_data != fetched_clients[expected_data['client_id']]:
            print_red(f"-- {expected_data}")
            print_green(f"++ {fetched_clients[expected_data['client_id']]}")
            raise Exception(f"Client with client_id {expected_data['client_id']} does not match the expected data")

## COMPARE THE EXECUTION PARAMS
cursor.execute("SELECT * FROM execution_params where client_id = 2;")
exec_params_data = cursor.fetchall()

## Comparing the 'init' params with the fetched data
for row, expected_data in INIT_EXEC_PARAMS.items():
    ## getting rows with the client_id and id
    fetched_data = [d for d in exec_params_data if d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id']]
    if len(fetched_data) == 0:
        print_green(f"++ {expected_data}")
        continue
    
    combined_dict = {x['parameter_name']: x['parameter_value'] for x in fetched_data}
    combined_dict = {"client_id": expected_data['client_id'], "id": expected_data['id']} | combined_dict
    
    if combined_dict != expected_data:
        print_red(f"-- {combined_dict}")
        print_green(f"++ {expected_data}")
    
    # deleting client_id and id rows from `exec_params_data`
    exec_params_data = [d for d in exec_params_data if not (d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id'])]
    

##### PFT EXEC PARAMS
for row, expected_data in PFT_EXEC_PARAMS.items():
    ## getting rows with the client_id and id
    fetched_data = [d for d in exec_params_data if d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id']]
    if len(fetched_data) == 0:
        print_green(f"++ {expected_data}")
        continue
    
    combined_dict = {x['parameter_name']: x['parameter_value'] for x in fetched_data}
    combined_dict = {"client_id": expected_data['client_id'], "id": expected_data['id']} | combined_dict
    
    if combined_dict != expected_data:
        print_red(f"-- {combined_dict}")
        print_green(f"++ {expected_data}")
    
    # deleting client_id and id rows from `exec_params_data`
    exec_params_data = [d for d in exec_params_data if not (d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id'])]
        


## STOP EXEC PARAMS
for row, expected_data in STOP_EXEC_PARAMS.items():
    ## getting rows with the client_id and id
    fetched_data = [d for d in exec_params_data if d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id']]
    if len(fetched_data) == 0:
        print_green(f"++ {expected_data}")
        continue
    
    combined_dict = {x['parameter_name']: x['parameter_value'] for x in fetched_data}
    combined_dict = {"client_id": expected_data['client_id'], "id": expected_data['id']} | combined_dict
    
    if combined_dict != expected_data:
        print_red(f"-- {combined_dict}")
        print_green(f"++ {expected_data}")
    
    # deleting client_id and id rows from `exec_params_data`
    exec_params_data = [d for d in exec_params_data if not (d['client_id'] == expected_data['client_id'] and d['id'] == expected_data['id'])]

## CHECK IF THERE ARE ANY ADDITIONAL ROWS
for row in exec_params_data:
    print_red(f"-- {row}")

## SYMBOL INFO
# cursor.execute("SELECT * FROM symbol_info;")
# symbol_info_data = cursor.fetchall()

# for row, expected_data in COIN_INFO_DICT.items():
#     ## getting rows with the client_id and id
#     fetched_data = [d for d in symbol_info_data if d['symbol'] == expected_data['symbol']]
#     if len(fetched_data) == 0:
#         print_green(f"++ {expected_data}")
#         continue
    
#     combined_dict = dict(fetched_data[0])
    
#     if combined_dict != expected_data:
#         print_red(f"-- {combined_dict}")
#         print_green(f"++ {expected_data}")
    
#     # deleting client_id and id rows from `exec_params_data`
#     symbol_info_data = [d for d in symbol_info_data if not (d['symbol'] == expected_data['symbol'])]


rand_num = random.randint(10000, 99999)
input_ = input(f"Do you want to update the DB: {rand_num} to confirm: ")
input_ = int(input_)

if input_ != rand_num:
    print("The DB will not be updated")
    sys.exit(0)
    

## UPDATE THE EXECUTION PARAMS
# cursor.execute("TRUNCATE TABLE execution_params;")
# conn.commit()

##
for _, data in INIT_EXEC_PARAMS.items():
    for key, value in data.items():
        if key in ['client_id', 'id']:
            continue
        
        cursor.execute("INSERT INTO execution_params (client_id, id, parameter_name, parameter_value) VALUES (%s, %s, %s, %s)", (data['client_id'], data['id'], key, value))
        conn.commit()

##
for _, data in PFT_EXEC_PARAMS.items():
    for key, value in data.items():
        if key in ['client_id', 'id']:
            continue
        
        cursor.execute("INSERT INTO execution_params (client_id, id, parameter_name, parameter_value) VALUES (%s, %s, %s, %s)", (data['client_id'], data['id'], key, value))
        conn.commit()

##
for _, data in STOP_EXEC_PARAMS.items():
    for key, value in data.items():
        if key in ['client_id', 'id']:
            continue
        
        cursor.execute("INSERT INTO execution_params (client_id, id, parameter_name, parameter_value) VALUES (%s, %s, %s, %s)", (data['client_id'], data['id'], key, value))
        conn.commit()

# ## UPDATE THE SYMBOL INFO
# cursor.execute("TRUNCATE TABLE symbol_info;")
# conn.commit()

#
# for _, data in COIN_INFO_DICT.items():
#     cursor.execute("INSERT INTO symbol_info (symbol, lot_size, tick_size, min_order_size, min_qty_inc, underlying, expiry_date, symbol_type) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", (data['symbol'], data['lot_size'], data['tick_size'], data['min_order_size'], data['min_qty_inc'], data['underlying'], data['expiry_date']))
#     conn.commit()

