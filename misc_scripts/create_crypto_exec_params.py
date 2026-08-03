
import yaml
import itertools
import json

def get_all_coins_info(get_base_mapping=False):
    ## Sort these price wise. Similar logic which was followed to create to `param_file`
    all_coins_dict = {"BTC": "BTC-USDT.PERP", "ETH": "ETH-USDT.PERP", "BNB": "BNB-USDT.PERP", "AAVE": "AAVE-USDT.PERP", "SOL": "SOL-USDT.PERP", "AVAX": "AVAX-USDT.PERP", "LINK": "LINK-USDT.PERP", 
                    "XRP": "XRP-USDT.PERP", "ADA": "ADA-USDT.PERP", "DOGE": "DOGE-USDT.PERP"}

    if get_base_mapping:
        return all_coins_dict

    # all_coins_ls = ["BTC", "ETH", "SOL", "XRP", "DOGE"]
    all_coins_ls = [x for x in all_coins_dict.keys()]
    all_coins_list = []
    for i in range(len(all_coins_ls)):
        for j in range(i+1, len(all_coins_ls)):
            all_coins_list.append(all_coins_ls[i] + "_" + all_coins_ls[j])
    
    return all_coins_list


def get_coin_pair_all_combinations():
    prefix_ls1 = ["5T", "15T", "30T", "60T", "120T", "240T", "480T", "720T", "1440T"]
    prefix_ls2 = ["LONG", "SHORT"]
    all_combinations = list(itertools.product(prefix_ls1, prefix_ls2))
    return get_all_coins_info(), all_combinations

##
def create_db_param_names_mleg():
    
    data = {}
    counter = 1
    all_coins_list, all_combinations = get_coin_pair_all_combinations()
    all_order_names = []
    for coin_pair in all_coins_list:
        for suffix in all_combinations:
            suffix_str = "_".join(suffix)
            order_name_ = f"{coin_pair}_{suffix_str}"
            all_order_names.append(order_name_)
            data[counter] = {
                "client_id": 4,
                "id": counter,
                "order_name": order_name_,
                "order_type": "pairs_init_exec_1"
            }
            counter += 1

    # Dump into YAML
    with open("tmp_orders.yaml", "w") as f:
        yaml.dump(data, f, sort_keys=False, default_flow_style=False)


def get_params_dict(duration, engine_passiveness, schedule_discretion, exposure_tolerance, alpha_tilt, strategy_params={"active_limit": True}):
    return {
        "duration": duration,
        "engine_passiveness": engine_passiveness,
        "schedule_discretion": schedule_discretion,
        "exposure_tolerance": exposure_tolerance,
        "alpha_tilt": alpha_tilt,
        "strategy_params": strategy_params
    }

def create_mleg_exec_params():
    all_coins_list, all_combinations = get_coin_pair_all_combinations()
    data = {}
    for coin_pair in all_coins_list:
        for suffix in all_combinations:
            suffix_str = "_".join(suffix)
            order_name_ = f"{coin_pair}_{suffix_str}"

            if suffix[0] in ["5T"]:
                duration = 30
            elif suffix[0] in ["15T", "30T", "60T"]:
                duration = 60
            elif suffix[0] in ["120T", "240T", "480T", "720T", "1440T"]:
                duration = 60
            else:
                raise Exception(f"The duration: {suffix[0]} is not valid")
            
            ##
            params_dict = get_params_dict(duration=duration, engine_passiveness=0.04, schedule_discretion=0.5, exposure_tolerance=1.0, alpha_tilt=1.0)
            data[order_name_] = params_dict

    
    ## 
    with open("tmp_mleg_exec_params.json", "w") as f:
        json.dump(data, f, indent=4)


def create_init_execution_db_params_names_mleg():
    prefix_ls1 = [("5T", "15T", "30T", "60T"), ("120T", "240T", "480T", "720T", "1440T")]
    prefix_ls2 = [""]
    all_combinations = list(itertools.product(prefix_ls1, prefix_ls2))
    return get_all_coins_info(), all_combinations


def create_init_db_params_names():
    """
    When starting the systems and entering with all the current positions
    """
    ## Tuples being grouped together.
    all_coins_list, all_combinations = create_init_execution_db_params_names_mleg()
    all_coins_mapping = get_all_coins_info(get_base_mapping=True)
    data = {}
    init_order_mapping = {}
    counter = 811 # Since we already have 810 params for mleg. Use (last Index + 1) from a. tmp_orders.yaml or client_state/exec_params.yaml
    all_order_names = []
    for coin_pair in all_coins_list:
        for suffix in all_combinations:
            suffix_str = join_nested_list(suffix)
            suffix_str = suffix_str[:-1]
            order_name_ = f"{coin_pair}_{suffix_str}_RestartOrder"
            all_order_names.append(order_name_)
            data[counter] = {
                "client_id": 4,
                "id": counter,
                "order_name": order_name_,
                "order_type": "pairs_init_exec_1"
            }

            ## all combination cartesian product
            cleaned_suffix = [t for t in suffix if t != ""]
            all_combinations_suffix = list(itertools.product(*cleaned_suffix))
            for combination_suffix in all_combinations_suffix:
                coin1, coin2 = coin_pair.split("_")
                base_coin1, base_coin2 = all_coins_mapping[coin1], all_coins_mapping[coin2]
                str_combination_suffix = "_".join(combination_suffix)
                init_param_name = f"{base_coin1}_{base_coin2}_{str_combination_suffix}"
                init_order_mapping[init_param_name] = counter
            
            ##
            counter += 1    
    
    with open("tmp_init_order.yaml", "w") as f:
        yaml.dump(data, f, sort_keys=False, default_flow_style=False)

    with open("tmp_init_order_mapping.json", "w") as f:
        json.dump(init_order_mapping, f, indent=4)

def nested_append(nested_iterable, list_to_append):
    for item in nested_iterable:
        if isinstance(item, list) or isinstance(item, tuple):
            nested_append(item, list_to_append)
        else:
            list_to_append.append(item)
    return list_to_append

def create_init_mleg_exec_params():
    all_coins_list, all_combinations = create_init_execution_db_params_names_mleg()
    data = {}
    for coin_pair in all_coins_list:
        for suffix in all_combinations:
            ##
            suffix_str = join_nested_list(suffix)
            suffix_str = suffix_str[:-1]
            order_name_ = f"{coin_pair}_{suffix_str}_RestartOrder"

            if suffix[0] == ("5T", "15T", "30T", "60T"):
                duration = 180
            elif suffix[0] == ("120T", "240T", "480T", "720T", "1440T"):
                duration = 300
            else:
                raise Exception(f"The duration: {suffix[0]} is not valid")
            
            ## To discuss later. `schedule_discretion` and `exposure_tolerance`
            params_dict = get_params_dict(duration=duration, engine_passiveness=0.04, schedule_discretion=0.5, exposure_tolerance=1.0, alpha_tilt=0.0)
            data[order_name_] = params_dict
    
    with open("tmp_init_mleg_exec_params.json", "w") as f:
        json.dump(data, f, indent=4)


def join_nested_list(nested_list):
    base_str = ""
    for item in nested_list:
        if isinstance(item, list) or isinstance(item, tuple):
            base_str += join_nested_list(item)
        else:
            if item != "":
                base_str += item + "_"
    
    return base_str


if __name__ == "__main__":
    create_db_param_names_mleg()
    create_init_db_params_names()
    create_mleg_exec_params()
    create_init_mleg_exec_params()
    pass


