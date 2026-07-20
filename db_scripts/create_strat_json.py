
import json
import psycopg2
import psycopg2.extras as psycopg2_e
from os.path import dirname, abspath
import sys
import json

sys.path.append("../")
from shared_codes.utils.config_utils import get_db_params

db_params = get_db_params()
conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host, port=db_params.port, database=db_params.database)
cursor = conn.cursor(cursor_factory=psycopg2_e.DictCursor)

"""
Purpose:
    - Create a json file that contains the trading models for each coin
    - The json file will be created for each split of trading models for each coin
"""

def divide_list(ls, n):
    """Divide a list into n nearly equal parts"""
    k, m = divmod(len(ls), n)
    return [ls[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(n)]


def main(asset_class):

    assert asset_class in ["som", "mangal"], "Invalid asset_class"

    query = """SELECT * FROM submodel_parameters WHERE model_parameters @> '{"is_live": 1}'::jsonb
                AND model_parameters ->> 'strategy_name' IN ('breakout', 'reversal')
                AND model_parameters ->> 'asset_class' = %s
                AND model_parameters ->> 'asset_type' = 'single';"""

    cursor.execute(query, (asset_class,))
    results = cursor.fetchall()

    ##
    get_all_coin_set = set()
    for dict_ in results:
        get_all_coin_set.add(dict_['model_parameters']['coin'])
        
    if MODE == "COIN_LIST":
        print(get_all_coin_set)
        return None

    PARAM_DICT = {} # coin: [trading_model_num]
    for dict_ in results:
        coin = dict_['model_parameters']['coin']
        PARAM_DICT.setdefault(coin, []).append(dict_['model_parameters']['parent_stratid'])

    ##
    model_dict = {}
    for coin, trading_model_list in PARAM_DICT.items():
        num = 0
        
        ##
        model_dict[coin] = {}
        split_ls = divide_list(trading_model_list, N_SPLIT_PER_COIN)
        
        for ls_ in split_ls:
            model_dict[coin][num] = ls_
            num += 1

    print(json.dumps(model_dict))


def pairs_momentum(asset_class):

    assert asset_class in ["som", "mangal"], "Invalid asset_class"

    query = """SELECT * FROM submodel_parameters WHERE model_parameters @> '{"is_live": 1}'::jsonb
                AND model_parameters ->> 'strategy_name' IN ('breakout')
                AND model_parameters ->> 'asset_class' = %s;"""

    cursor.execute(query, (asset_class,))
    results = cursor.fetchall()

    pairs_dict = {}
    for parent_model, dict_ in results:
        key_ = f"{dict_['coin1']}_{dict_['coin2']}"
        
        if key_ not in pairs_dict:
            pairs_dict[key_] = {"model_process_dict": {"0": []}, 
                                "coin_1": dict_['coin1'], 
                                "coin_2": dict_['coin2']}

        ###
        pairs_dict[key_]["model_process_dict"]["0"].append(parent_model)


    import ipdb; ipdb.set_trace()
    print(json.dumps(pairs_dict, indent=4))



if __name__ == "__main__":
    
    MODE = "STRAT_LIST" # "STRAT_LIST, COIN_LIST
    N_SPLIT_PER_COIN = 2
    main('mangal')
    # pairs_momentum('mangal')
