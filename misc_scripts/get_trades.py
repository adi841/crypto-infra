
import pandas as pd
import datetime as dt
import sys; sys.path.append('..')

from shared_codes.utils.config_utils import connect_postgre

import warnings
warnings.filterwarnings("ignore")


def get_historical_trades(ret_models=False):
    ##
    conn, cursor = connect_postgre(db_user='tsdbadmin')

    distinct_submodels_query = """SELECT DISTINCT parent_trading_model FROM live_signals where signal_floor_time >= '2025-01-08 11:38:00';"""
    cursor.execute(distinct_submodels_query)

    distinct_submodels = [x["parent_trading_model"] for x in cursor.fetchall()]
    if ret_models:
        return distinct_submodels

    ##
    total_submodels = len(distinct_submodels)
    for i, parent_trading_model in enumerate(distinct_submodels):
        print(i, total_submodels)
        query_ = f"""
            WITH ranked_signals AS (
                SELECT 
                    signal_time,
                    signal_floor_time,
                    signal_id,
                    parent_trading_model,
                    signal,
                    price,
                    execution_type,
                    is_tp_sl,
                    ROW_NUMBER() OVER (PARTITION BY parent_trading_model ORDER BY signal_time) AS row_num
                FROM live_signals
                WHERE parent_trading_model = {parent_trading_model} -- Replace with the desired parent_trading_model
            )
            SELECT 
                t1.*,
                t2.signal AS prev_signal
            FROM ranked_signals t1
            LEFT JOIN ranked_signals t2
                ON t1.row_num = t2.row_num + 1
            WHERE t1.signal != t2.signal;
        """
        cursor.execute(query_)

        ##
        df = pd.DataFrame(cursor.fetchall())

        if len(df) > 0:
            print(f"Parent Trading Model: {parent_trading_model}")
            df.to_csv(f"all_trades/{parent_trading_model}.csv", index=False)
    
    ##
    conn.close()
    cursor.close()


def compile_historical_trades():
    conn, cursor = connect_postgre(db_user='tsdbadmin')

    parent_symbol_mapping_query = f"""
    SELECT 
        parent_trading_model,
        model_parameters->>'coin' AS coin
    FROM submodel_parameters
    WHERE parent_trading_model <= 70000001;
    """

    cursor.execute(parent_symbol_mapping_query)
    parent_symbol_mapping = {x["parent_trading_model"]: x["coin"] for x in cursor.fetchall()}

    import os
    import glob

    all_files = glob.glob("all_trades/*.csv")
    df = pd.DataFrame()
    for f in all_files:
        print(f)
        df_tmp = pd.read_csv(f)
        df_tmp["symbol_name"] = df_tmp["parent_trading_model"].map(parent_symbol_mapping)
        df_tmp = df_tmp[["signal_floor_time", "signal", "price", "parent_trading_model", "symbol_name", "prev_signal",  "is_tp_sl"]]

        ##
        df = pd.concat([df, df_tmp])


    df.to_csv("all_trades.csv", index=False)


def get_trading_info():
    conn, cursor = connect_postgre(db_user="signal_generation")

    strat_ls = get_historical_trades(ret_models=True)
    import ipdb; ipdb.set_trace()

    strat_tup = tuple(strat_ls)
    query_ = """select parent_trading_model, child_trading_model, client_id from child_id_info where parent_trading_model in {};""".format(strat_tup)
    cursor.execute(query_)
    data_parent_child = cursor.fetchall()

    child_client_dict = {}
    parent_child_dict = {}
    all_child_list = []
    for data_dict in data_parent_child:
        # client_child_dict.setdefault(data_dict['client_id'], []).append(data_dict['child_trading_model'])
        child_client_dict[data_dict['child_trading_model']] = data_dict['client_id']
        parent_child_dict.setdefault(data_dict['parent_trading_model'], []).append(data_dict['child_trading_model'])
        all_child_list.append(data_dict['child_trading_model'])

    ##
    all_child_tup = tuple(all_child_list)
    query_ = f"""
        WITH RankedModels AS (
            SELECT
                timestamp,
                child_trading_model,
                weight_mantissa,
                weight_exponent,
                quantity,
                ROW_NUMBER() OVER (PARTITION BY child_trading_model ORDER BY timestamp DESC) AS rn
            FROM 
                model_weight
            WHERE
                child_trading_model in {all_child_tup}
        )
        SELECT 
            timestamp,
            child_trading_model,
            weight_mantissa,
            weight_exponent,
            quantity
        FROM 
            RankedModels
        WHERE 
            rn = 1;
    """

    cursor.execute(query_)
    data_lots = cursor.fetchall()

    ##
    lots_dict = {}
    for data_dict in data_lots:
        assert data_dict['weight_exponent'] is None, "Weight Exponent is not None"
        assert data_dict['weight_mantissa'] is None, "Weight Mantissa is not None"
        lots_dict[data_dict['child_trading_model']] = data_dict['quantity']
    
    ## client info
    query_ = "select * from clients;"
    cursor.execute(query_)
    client_info = cursor.fetchall()
    client_info_dict = {}
    for data in client_info:
        client_info_dict[data['client_id']] = data['name'] + "_" + data['asset_class']

    ##
    conn.close(); cursor.close()
    import ipdb; ipdb.set_trace()
    pd.DataFrame(lots_dict, index=["weight"]).T.to_csv("live_weights")
    return child_client_dict, parent_child_dict, lots_dict, client_info_dict


if __name__ == '__main__':
    # get_historical_trades()
    # compile_historical_trades()
    get_trading_info()


