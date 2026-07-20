import pandas as pd
import psycopg2
import psycopg2.extras as psycopg2_e
import hjson
import argparse
from os.path import dirname, abspath
import sys
import copy
import json

import warnings
warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser()
parser.add_argument("--config_path", help="file_path", required=True, type=str)
parser.add_argument("--asset_class", help="asset_class", required=True, type=str, choices=['som', "mangal"])
parser.add_argument("--client_id", help="client_id", required=True, type=int)
parser.add_argument("--dry_run", help="dry_run", required=True, type=int, choices=[0, 1])

# RUN DIR: /home/ubuntu/crypto-infra/db_scripts
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_childID_trading_params.py --dry_run 0 --asset_class som --config_path /home/ubuntu/crypto-infra/dump_files/child_id_params.hjson
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_childID_trading_params.py --dry_run 0 --asset_class som --config_path /home/ubuntu/crypto-infra/dump_files/child_id_params.hjson

args = parser.parse_args()
import sys; sys.path.append("../")

from shared_codes.utils.config_utils import connect_postgre

###
conn, cursor = connect_postgre(db_user='tsdbadmin')

## Query all parent trading models
# query = """SELECT * FROM submodel_parameters WHERE model_parameters @> '{"is_live": 1}'::jsonb
#             AND model_parameters ->> 'asset_class' = %s;"""

query = """SELECT * FROM submodel_parameters WHERE model_parameters ->> 'asset_class' = %s;"""

cursor.execute(query, (args.asset_class,))
all_parentID_params = cursor.fetchall()

## Query all child_id mappings
query_ = "select parent_trading_model,child_trading_model,client_id from child_id_info;"
df_child_mapping = pd.read_sql(query_, conn)

## get all clients for the asset class
# query_ = "select * from clients where asset_class = %s;"
# cursor.execute(query_, (args.asset_class,))
# all_cln_ids = [x['client_id'] for x in cursor.fetchall()]

with open(args.config_path, "r") as f:
    config = hjson.load(f)

## All the child_id rows of the `asset_class`
total_rows = df_child_mapping[df_child_mapping['client_id'] == args.client_id].shape[0]

## Security symbol dict check
assert "symbol_mapping" in config[args.asset_class], "symbol_mapping not found in config"

symbol_mapping = config[args.asset_class].pop("symbol_mapping")
dump_df = pd.DataFrame()
for _, items in config[args.asset_class].items():
    filters = items['filters']
    cln_id = filters.pop("client_id", None)
    # cln_id = filters.get("client_id", None)
    assert cln_id is not None, "client_id not found in filters"

    df_child_tmp = df_child_mapping[df_child_mapping['client_id'] == cln_id]
    assert len(df_child_tmp) > 0, f"Client ID {cln_id} not found in child_id_mapping"

    parent_trading_models = df_child_tmp['parent_trading_model'].tolist()

    tmp_parentID_params = copy.deepcopy(all_parentID_params)
    for filter_key, filter_val in filters.items():
        filtered_params = []
        if isinstance(filter_val, str):
            filter_val_ls = filter_val.split("|")
        else:
            filter_val_ls = [filter_val]
            
        for x in tmp_parentID_params:
            if x['model_parameters'][filter_key] in filter_val_ls:
                filtered_params.append(x)

        tmp_parentID_params = copy.deepcopy(filtered_params)

    ## Taking only the ones that are in `parent_trading_models`
    tmp_parentID_params = [x for x in tmp_parentID_params if x['parent_trading_model'] in parent_trading_models]

    # Dict: {parentID: {"symbol", "exec_type"}}
    parentID_symbol_execType = {}
    for parentID_param in copy.deepcopy(tmp_parentID_params):
        if parentID_param['model_parameters']['asset_type'] == 'pairs':
            parentID_1 = parentID_param['parent_trading_model']
            strategy_name = parentID_param['model_parameters']['strategy_name']
            coin1, coin2 = parentID_param['model_parameters']['coin1'], parentID_param['model_parameters']['coin2']
            if strategy_name in ["reversal1", "reversal2", "qreversal1", "qreversal2"]:
                parentID_2 = parentID_1 + 2 # because of second entry in reversals models

                parentID_symbol_execType[parentID_1] = {"symbol": coin1, 
                                                        "exec_type": parentID_param['model_parameters']['exec_type']}
                
                ##
                parentID_symbol_execType[parentID_2] = {"symbol": coin1, 
                                                        "exec_type": parentID_param['model_parameters']['exec_type']}
            
            elif strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
                parentID_symbol_execType[parentID_1] = {"symbol": coin1,
                                                        "exec_type": parentID_param['model_parameters']['exec_type']}

            ## New magha sleeves (suffix-less exec ids, one per pair): trading-params rows
            ## for BASE cells only — leg-2 (+1/+3) and tranche-2 (+2) child ids are
            ## registered in child_id_info but deliberately get no child_id_params row
            ## (same convention as the legacy pairs strategies).
            elif strategy_name in ["pair_relative_value", "pair_momentum", "pair_lead_lag"]:
                parentID_symbol_execType[parentID_1] = {"symbol": coin1,
                                                        "exec_type": parentID_param['model_parameters']['exec_type']}
            else:
                raise ValueError(f"Unknown strategy_name: {parentID_param['model_parameters']['strategy_name']}")

        elif parentID_param['model_parameters']['asset_type'] == 'single':
            strategy_name = parentID_param['model_parameters']['strategy_name']
            parent_trading_model1 = parentID_param['parent_trading_model']
            if strategy_name in ["reversal1", "reversal2"]:
                coin1, coin2 = parentID_param['model_parameters']['coin'], parentID_param['model_parameters']['coin']
                parent_trading_model2 = parent_trading_model1 + 1
                parentID_symbol_execType[parent_trading_model1] = {"symbol": coin1, 
                                                                    "exec_type": parentID_param['model_parameters']['exec_type']}
                
                ##
                parentID_symbol_execType[parent_trading_model2] = {"symbol": coin1,
                                                                    "exec_type": parentID_param['model_parameters']['exec_type']}

                ##
                tmp_parentID_params.append({"parent_trading_model":parentID_param['parent_trading_model']+1})

            elif strategy_name in ["breakout1", "breakout2", "breakout3", "breakout4"]:
                parentID_symbol_execType[parent_trading_model1] = {"symbol": parentID_param['model_parameters']['coin'], 
                                                                    "exec_type": parentID_param['model_parameters']['exec_type']}
            
            else:
                raise ValueError(f"Unknown strategy_name: {parentID_param['model_parameters']['strategy_name']}")
        else:
            raise ValueError(f"Unknown asset_type: {parentID_param['model_parameters']['asset_type']}")            


    ##
    filtered_parentIDs = [x['parent_trading_model'] for x in tmp_parentID_params]
    if len(filtered_parentIDs) == 0:
        print(f"No parent trading models found for client_id: {cln_id} and filters: {json.dumps(filters, indent=4)}")
        continue

    assert len(filtered_parentIDs) > 0, f"No parent trading models found for client_id: {cln_id} and filters: {filters}"

    ## check if all parent trading models are present in the child_id_mapping
    append_chd_ids = df_child_mapping[df_child_mapping['parent_trading_model'].isin(filtered_parentIDs)]
    append_chd_ids = append_chd_ids.drop(columns=['client_id'])

    tmp_df = pd.DataFrame()
    tmp_df = pd.concat([tmp_df, append_chd_ids], axis=1)

    ##
    for key, val in items["parameters"].items():
        tmp_df[key] = val
    
    # Adding symbol/execution_type
    tmp_df['security_symbol'] = tmp_df['parent_trading_model'].map(lambda x: symbol_mapping[parentID_symbol_execType[x]['symbol']])
    tmp_df['execution_type'] = tmp_df['parent_trading_model'].map(lambda x: parentID_symbol_execType[x]['exec_type'])

    # CHeck if `child_trading_model` is already present in the dump_df
    assert not tmp_df['child_trading_model'].duplicated().any(), "Duplicate child_trading_model found"
    
    if not dump_df.empty:
        assert not tmp_df['child_trading_model'].isin(dump_df['child_trading_model']).any(), "Duplicate child_trading_model found"

    ##
    dump_df = pd.concat([dump_df, tmp_df], ignore_index=True)


## Check if the total child ids in DB match the total child ids in the dump_df
# assert dump_df.shape[0] == total_rows, "Mismatch in total rows"

## CHECKS BEFORE DUMPING
query = f"select * from child_id_params where client_id = {args.client_id};"
existing_df = pd.read_sql(query, conn)

# Compare existing data with new data
# Merging on 'child_trading_model' to find matches
comparison_df = pd.merge(dump_df, existing_df, on='child_trading_model', suffixes=('_new', '_existing'))

# Identify rows where any column does not match
if not comparison_df.empty:
    ## new data
    new_df = comparison_df.filter(like='_new')
    new_df = new_df.rename(columns={x: x.replace('_new', '') for x in new_df.columns})

    ## existing data
    db_df = comparison_df.filter(like='_existing')
    db_df = db_df.rename(columns={x: x.replace('_existing', '') for x in db_df.columns})

    ## compare only the columns present on both sides, aligned; str-compare avoids
    ## dtype false positives (DB ints vs hjson ints, NULL vs None)
    common_cols = sorted(set(new_df.columns) & set(db_df.columns))
    mismatch_mask = (new_df[common_cols].astype(str) != db_df[common_cols].astype(str)).any(axis=1)
    mismatches = comparison_df[mismatch_mask]

    # Check if there are mismatches and handle them
    if not mismatches.empty:
        print("\nWARNING: existing child_id_params rows differ from the new data:\n")
        print(mismatches.to_string())
        inp_ = input("Overwrite them? (y/n): ")
        if inp_.lower() != 'y':
            print("Exiting...")
            sys.exit(0)

    else:
        print("\n\nAll matching child_trading_model entries are consistent with existing data.\n\n")

if args.dry_run:
    print("Dry run mode. Exiting without dumping data")
    sys.exit(0)


col_order = ['parent_trading_model', 'child_trading_model', 'security_symbol', 'client_id', 'destination', 'init_algo_regular_hours', 'init_algo_off_hours', 'init_2nd_entry_execution_algo', 'pft_take_execution_algo', 'stop_loss_execution_algo', \
             'exit_execution_algo', 'execution_type', 'exchange', 'account', 'use_table_symbol']
dump_df = dump_df[col_order]

print(f"Dumping {dump_df.shape[0]} rows to child_id_params table")
tuples = [tuple(x) for x in dump_df.to_numpy()]

# SQL query template
query = """
            INSERT INTO child_id_params (parent_trading_model, child_trading_model, security_symbol, client_id, destination, init_algo_regular_hours, init_algo_off_hours, init_2nd_entry_execution_algo, pft_take_execution_algo, stop_loss_execution_algo, exit_execution_algo, execution_type, exchange, account, use_table_symbol)
            VALUES %s
            ON CONFLICT (parent_trading_model, child_trading_model) 
            DO UPDATE SET
                security_symbol = excluded.security_symbol,
                client_id = excluded.client_id,
                destination = excluded.destination,
                init_algo_regular_hours = excluded.init_algo_regular_hours,
                init_algo_off_hours = excluded.init_algo_off_hours,
                init_2nd_entry_execution_algo = excluded.init_2nd_entry_execution_algo,
                pft_take_execution_algo = excluded.pft_take_execution_algo,
                stop_loss_execution_algo = excluded.stop_loss_execution_algo,
                exit_execution_algo = excluded.exit_execution_algo,
                execution_type = excluded.execution_type,
                exchange = excluded.exchange,
                account = excluded.account,
                use_table_symbol = excluded.use_table_symbol;
        """

##
psycopg2.extras.execute_values(cursor, query, tuples, page_size=1000)
conn.commit()

cursor.close()
conn.close()
