
import hjson
from shared_codes.utils.config_utils import connect_postgre
import os


def signal_mismatch_config_check(config, asset_type, brk_rev):
    if asset_type == "single_asset":
        if brk_rev == "breakout":
            assert config ==  {
                        "entry": {
                            "exec_purpose": "sa_init_exec_entry",
                            "match_type": 1,
                            "is_quoting": 1, # 1 = yes, 0 = no
                            "is_entry": 1, # 1 = yes, 0 = no
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "normal_exit": {
                            "exec_purpose": "sa_init_exec_exit",
                            "match_type": 1, 
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "stop_loss": {
                            "exec_purpose": "sa_stop_loss_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [-1000, -800] # signal case will always within this range.
                        },
                        "pft_take": {
                            "exec_purpose": "sa_pft_take_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [10000, 12000] # signal case will always within this range.
                        },
                        "sl_market_exit": {
                            "exec_purpose": "sa_sl_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [-1000, -800]
                        },
                        "tp_market_exit": {
                            "exec_purpose": "sa_tp_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [10000, 12000] # signal case will always within this range.
                        },
                        "imbalance_market_exit": {
                            "exec_purpose": "sa_imbalance_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        }
                    }
        
        elif brk_rev == "reversal":
            assert config == {
                        "entry": {
                            "exec_purpose": "sa_init_exec_entry",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 1,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "second_entry": {
                            "exec_purpose": "sa_init_exec_2nd_entry",
                            "match_type": 1,
                            "is_quoting": 0,
                            "is_entry": 1,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "normal_exit": {
                            "exec_purpose": "sa_init_exec_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "stop_loss": {
                            "exec_purpose": "sa_stop_loss_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [-1000, -800] # signal case will always within this range.
                        },
                        "pft_take": {
                            "exec_purpose": "sa_pft_take_exit",
                            "match_type": 1,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [10000, 12000] # signal case will always within this range.
                        },
                        "sl_market_exit": {
                            "exec_purpose": "sa_sl_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [-1000, -800] # signal case will always within this range.
                        },
                        "tp_market_exit": {
                            "exec_purpose": "sa_tp_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [10000, 12000] # signal case will always within this range.
                        },
                        "imbalance_market_exit": {
                            "exec_purpose": "sa_imbalance_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        }
                    }
    
    elif asset_type == "pairs":
        if brk_rev == "breakout":
            assert config == {
                        "entry": {
                            "exec_purpose": "pairs_init_exec_entry",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 1,
                            "case_range": [-1000, 12000] # since its pairs, all the entry and exit cases will be within this range.
                        },
                        "normal_exit": {
                            "exec_purpose": "pairs_init_exec_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [-1000, 12000] # since its pairs, all the entry and exit cases will be within this range.
                        },
                        "stop_loss": {
                            "exec_purpose": "pairs_stop_loss_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [-1000, -800] # signal case will always within this range.
                        },
                        "pft_take": {
                            "exec_purpose": "pairs_pft_take_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [10000, 12000] # signal case will always within this range.
                        },
                        "imbalance_market_exit": {
                            "exec_purpose": "pairs_imbalance_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                    }
        
        elif brk_rev == "reversal":
            assert config == {
                        "entry": {
                            "exec_purpose": "pairs_init_exec_entry",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 1,
                            "case_range": [-1000, 12000] # signal case will always within this range.
                        },
                        "second_entry": {
                            "exec_purpose": "pairs_init_exec_2nd_entry",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 1,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "normal_exit": {
                            "exec_purpose": "pairs_init_exec_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [-1000, 12000] # signal case will always within this range.
                        },
                        "stop_loss": {
                            "exec_purpose": "pairs_stop_loss_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [-1000, -800] # signal case will always within this range.
                        },
                        "pft_take": {
                            "exec_purpose": "pairs_pft_take_exit",
                            "match_type": 1,
                            "is_quoting": 1,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                        "imbalance_market_exit": {
                            "exec_purpose": "pairs_imbalance_market_exit",
                            "match_type": 0,
                            "is_quoting": 0,
                            "is_entry": 0,
                            "case_range": [0, 9000] # signal case will always within this range.
                        },
                    }


def checks_vaisakha_som_config(filepath, branch):
    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        exec_config = config['execution_config']
        data_config = config['data_config']
        signal_mismatch_config = config['signal_mismatch_config']
        signal_gen_config = config['signal_gen_config']

    ##
    assert exec_config['client_id'] == 4, "Client ID is not correct"
    assert exec_config['num_workers'] < 3, "Number of workers is not correct"
    assert 3 <= exec_config["max_data_missing"] <= 4, "Max data missing is not correct"
    assert exec_config["ratio_round_decimal"] == 10, "Ratio round decimal is not correct"
    assert exec_config["error_state_timeout"] <= 300, "Error state timeout is not correct"
    assert exec_config['exchange'] == ['okx'], "Exchange is not correct"
    assert exec_config['netting'] == 0, "Netting is not correct"
    assert exec_config['leverage'] == 5, "Leverage is not correct"
    assert exec_config['use_compounding'] == 1, "Compounding is not correct"
    
    ## Read global settings
    parent_dir = os.path.dirname(os.path.abspath(filepath))
    global_settings_filepath = os.path.join(parent_dir, "global_settings.hjson")
    with open(global_settings_filepath, 'r') as f:
        global_settings = hjson.load(f)
        socket_config = global_settings['socket_config']

    if branch == "main":
        assert exec_config["base_rest_url"] == "https://use2.treadfi.com", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://use2.treadfi.com", "Base ws url is not correct"
       
    elif branch in ["dev", "uat"]:
        assert exec_config["base_rest_url"] == "https://use2.treadfi.com", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://use2.treadfi.com", "Base ws url is not correct"
        # assert exec_config['gmv'] == 20_000, "GMV is not correct"

    ## TENACITY RETRY CONFIG ##
    assert exec_config['tenacity_retry_config']["max_retry"] < 20, "Max retry is not correct"
    assert exec_config['tenacity_retry_config']["retry_interval"] < 10, "Retry interval is not correct"

    ##
    max_cln_req_time = 0        
    for req_type, req_dict_val in exec_config['request_retry_config'].items():
        max_time = (req_dict_val['max_retry'] + 1)*(req_dict_val['retry_interval'])
        max_cln_req_time = max(max_cln_req_time, max_time)

    assert max_cln_req_time > 0, "Max client request time is not correct"
    assert exec_config['zmq_config']['exec_client_timeout'] > max_cln_req_time, "ZMQ client timeout is not correct"

    ###
    assert exec_config["request_timeout_config"]["place_order"] >= 10, "Place order timeout is not correct"
    assert exec_config["request_timeout_config"]["cancel_order"] >= 10, "Cancel order timeout is not correct"
    assert exec_config["request_timeout_config"]["get_order_detail"] >= 2, "get_order_details timeout is not correct"
    assert exec_config["request_timeout_config"]["modify_order"] >= 2, "get_order_details timeout is not correct"

    #####
    assert exec_config["request_retry_config"]["place_order"]["max_retry"] >= 1, "Place order retry is not correct"
    assert 120 > exec_config["request_retry_config"]["place_order"]["retry_interval"] >= 30, "Place order retry is not correct"
    
    assert exec_config["request_retry_config"]["cancel_order"]["max_retry"] >= 1, "Cancel order retry is not correct"
    assert 120 > exec_config["request_retry_config"]["cancel_order"]["retry_interval"] >= 30, "Cancel order retry is not correct"

    assert exec_config["request_retry_config"]["get_order_detail"]["max_retry"] >= 1, "Get order details retry is not correct"
    assert 20 > exec_config["request_retry_config"]["get_order_detail"]["retry_interval"] >= 10, "Get order details retry is not correct"

    assert exec_config["request_retry_config"]["modify_order"]["max_retry"] >= 1, "Modify order retry is not correct"
    assert 120 > exec_config["request_retry_config"]["modify_order"]["retry_interval"] >= 30, "Modify order retry is not correct"

    ##
    assert exec_config["reconciliation_config"]["reconciliation_interval"] < 30, "Reconciliation interval is not correct"
    assert 2000 > exec_config["reconciliation_config"]["reconciliation_lookback"] > 600, "Reconciliation lookback is not correct"

    ## DATA CONFIG CHECKS
    assert data_config["shm_config"]["instrument_status"]["name"] == "instrument_status_snapshot", "Instrument status shm name is not correct"
    assert 400 < data_config["shm_config"]["instrument_status"]["num_instruments"] < 5000, "Instrument status shm size is not correct"
    assert data_config["shm_config"]["instrument_status"]["row_format"] == "i i i q i", "Instrument status shm name is not correct"

    assert data_config["shm_config"]["l2_trade"]["name"] == "l2_trade_snapshot", "l2_trade shm name is not correct"
    assert 400 < data_config["shm_config"]["l2_trade"]["num_instruments"] < 5000, "l2_trade shm size is not correct"
    assert data_config["shm_config"]["l2_trade"]["num_levels"] == 10, "l2_trade shm num levels is not correct"
    assert data_config["shm_config"]["l2_trade"]["price_exponent"] == -9, "l2_trade shm num price exponent is not correct"

    ## DATA CONFIG CHECKS
    assert data_config["shm_config"]["instrument_atr"]["name"] == "instrument_atr_snapshot", "Instrument status shm name is not correct"
    assert 400 < data_config["shm_config"]["instrument_atr"]["num_instruments"] < 5000, "Instrument status shm size is not correct"
    assert data_config["shm_config"]["instrument_atr"]["price_exponent"] == -9, "Instrument status shm name is not correct"
    assert data_config["shm_config"]["instrument_atr"]["row_format"] == "i i i q i", "Instrument status shm name is not correct"
    
    assert 150 > data_config["shm_config"]["logging"]["max_update_diff"] > 110, "Max update diff is not correct"
    assert 330 > data_config["shm_config"]["logging"]["data_check_interval"] > 1, "data_check_interval is not correct"
    assert 330 > data_config["shm_config"]["logging"]["socket_status_interval"] > 1, "socket_status_interval is not correct"

    ##
    assert exec_config['zmq_data'] == signal_gen_config['zmq_data'] == "ipc://@data_router", "ZMQ data is not correct"
    assert exec_config['data_socket_timeout'] > 30, "Data socket timeout is not correct"
    assert exec_config['signal_socket_timeout'] > 100, "Heartbeat interval is not correct"
    assert exec_config['signal_quota'] > 5, "Signal quota is not correct"
    assert exec_config['signal_ack_timeout'] > 30, "Signal ack timeout is not correct"
    assert exec_config['signal_resend_limit'] < 3, "Signal resend limit is not correct"
    assert 10 > exec_config['initial_process_count'] > 0, "Initial process count is not correct"

    ## signal gen config checks
    assert signal_gen_config['lookback_days'] == 300, "Lookback days is not correct"

    assert signal_gen_config["time_zone"] == "UTC", "Time zone is not correct"
    assert signal_gen_config["offset"] == "00:00:00", "Offset is not correct"
    assert signal_gen_config["deque_maxlen"] == 3, "Deque maxlen is not correct"
    assert signal_gen_config["max_data_retry"] == 6, "Max data retry is not correct"
    assert signal_gen_config["data_retry_interval"] == 1, "Data retry interval is not correct"

    # SIGNAL MISMATCH CONFIG CHECKS
    signal_mismatch_config_check(signal_mismatch_config["single_asset"]["breakout"], "single_asset", "breakout")
    signal_mismatch_config_check(signal_mismatch_config["single_asset"]["reversal"], "single_asset", "reversal")
    signal_mismatch_config_check(signal_mismatch_config["pairs"]["breakout"], "pairs", "breakout")
    signal_mismatch_config_check(signal_mismatch_config["pairs"]["reversal"], "pairs", "reversal")

    ##
    # socket_config
    for strategy_name, strategy_dict in signal_gen_config["coin_param"].items():
        for asset_key, asset_signal_gen_dict in strategy_dict.items():
            assert str(asset_signal_gen_dict["socket_key"]) in socket_config, "Socket key is not correct"


def checks_vaisakha_som_execution_params(filepath, branch):
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        mleg_config = config['mleg']
        init_order_params = config['init_order_params']
        grouping_order_params = config['grouping_order_params']
    
    ##
    assert grouping_order_params["grouping_order_interval"] < 15, "Grouping order interval is not correct"
    assert grouping_order_params["grouping_order_offset"] < grouping_order_params["grouping_order_interval"], "Grouping order offset is not correct"
    assert grouping_order_params["order_update_interval"] < 5, "Order update interval is not correct"
    
    ##
    assert init_order_params['key'] == ["coin1", "coin2", "agg_time"], "Init order params key is not correct"
    assert init_order_params['trading_pair_param_mapping'] == {
                "BTC-USDT.PERP_ETH-USDT.PERP_5T": 181,
                "BTC-USDT.PERP_ETH-USDT.PERP_15T": 181,
                "BTC-USDT.PERP_ETH-USDT.PERP_30T": 181,
                "BTC-USDT.PERP_ETH-USDT.PERP_60T": 181,
                "BTC-USDT.PERP_ETH-USDT.PERP_120T": 182,
                "BTC-USDT.PERP_ETH-USDT.PERP_240T": 182,
                "BTC-USDT.PERP_ETH-USDT.PERP_480T": 182,
                "BTC-USDT.PERP_ETH-USDT.PERP_720T": 182,
                "BTC-USDT.PERP_ETH-USDT.PERP_1440T": 182,
                "BTC-USDT.PERP_SOL-USDT.PERP_5T": 183,
                "BTC-USDT.PERP_SOL-USDT.PERP_15T": 183,
                "BTC-USDT.PERP_SOL-USDT.PERP_30T": 183,
                "BTC-USDT.PERP_SOL-USDT.PERP_60T": 183,
                "BTC-USDT.PERP_SOL-USDT.PERP_120T": 184,
                "BTC-USDT.PERP_SOL-USDT.PERP_240T": 184,
                "BTC-USDT.PERP_SOL-USDT.PERP_480T": 184,
                "BTC-USDT.PERP_SOL-USDT.PERP_720T": 184,
                "BTC-USDT.PERP_SOL-USDT.PERP_1440T": 184,
                "BTC-USDT.PERP_XRP-USDT.PERP_5T": 185,
                "BTC-USDT.PERP_XRP-USDT.PERP_15T": 185,
                "BTC-USDT.PERP_XRP-USDT.PERP_30T": 185,
                "BTC-USDT.PERP_XRP-USDT.PERP_60T": 185,
                "BTC-USDT.PERP_XRP-USDT.PERP_120T": 186,
                "BTC-USDT.PERP_XRP-USDT.PERP_240T": 186,
                "BTC-USDT.PERP_XRP-USDT.PERP_480T": 186,
                "BTC-USDT.PERP_XRP-USDT.PERP_720T": 186,
                "BTC-USDT.PERP_XRP-USDT.PERP_1440T": 186,
                "BTC-USDT.PERP_DOGE-USDT.PERP_5T": 187,
                "BTC-USDT.PERP_DOGE-USDT.PERP_15T": 187,
                "BTC-USDT.PERP_DOGE-USDT.PERP_30T": 187,
                "BTC-USDT.PERP_DOGE-USDT.PERP_60T": 187,
                "BTC-USDT.PERP_DOGE-USDT.PERP_120T": 188,
                "BTC-USDT.PERP_DOGE-USDT.PERP_240T": 188,
                "BTC-USDT.PERP_DOGE-USDT.PERP_480T": 188,
                "BTC-USDT.PERP_DOGE-USDT.PERP_720T": 188,
                "BTC-USDT.PERP_DOGE-USDT.PERP_1440T": 188,
                "ETH-USDT.PERP_SOL-USDT.PERP_5T": 189,
                "ETH-USDT.PERP_SOL-USDT.PERP_15T": 189,
                "ETH-USDT.PERP_SOL-USDT.PERP_30T": 189,
                "ETH-USDT.PERP_SOL-USDT.PERP_60T": 189,
                "ETH-USDT.PERP_SOL-USDT.PERP_120T": 190,
                "ETH-USDT.PERP_SOL-USDT.PERP_240T": 190,
                "ETH-USDT.PERP_SOL-USDT.PERP_480T": 190,
                "ETH-USDT.PERP_SOL-USDT.PERP_720T": 190,
                "ETH-USDT.PERP_SOL-USDT.PERP_1440T": 190,
                "ETH-USDT.PERP_XRP-USDT.PERP_5T": 191,
                "ETH-USDT.PERP_XRP-USDT.PERP_15T": 191,
                "ETH-USDT.PERP_XRP-USDT.PERP_30T": 191,
                "ETH-USDT.PERP_XRP-USDT.PERP_60T": 191,
                "ETH-USDT.PERP_XRP-USDT.PERP_120T": 192,
                "ETH-USDT.PERP_XRP-USDT.PERP_240T": 192,
                "ETH-USDT.PERP_XRP-USDT.PERP_480T": 192,
                "ETH-USDT.PERP_XRP-USDT.PERP_720T": 192,
                "ETH-USDT.PERP_XRP-USDT.PERP_1440T": 192,
                "ETH-USDT.PERP_DOGE-USDT.PERP_5T": 193,
                "ETH-USDT.PERP_DOGE-USDT.PERP_15T": 193,
                "ETH-USDT.PERP_DOGE-USDT.PERP_30T": 193,
                "ETH-USDT.PERP_DOGE-USDT.PERP_60T": 193,
                "ETH-USDT.PERP_DOGE-USDT.PERP_120T": 194,
                "ETH-USDT.PERP_DOGE-USDT.PERP_240T": 194,
                "ETH-USDT.PERP_DOGE-USDT.PERP_480T": 194,
                "ETH-USDT.PERP_DOGE-USDT.PERP_720T": 194,
                "ETH-USDT.PERP_DOGE-USDT.PERP_1440T": 194,
                "SOL-USDT.PERP_XRP-USDT.PERP_5T": 195,
                "SOL-USDT.PERP_XRP-USDT.PERP_15T": 195,
                "SOL-USDT.PERP_XRP-USDT.PERP_30T": 195,
                "SOL-USDT.PERP_XRP-USDT.PERP_60T": 195,
                "SOL-USDT.PERP_XRP-USDT.PERP_120T": 196,
                "SOL-USDT.PERP_XRP-USDT.PERP_240T": 196,
                "SOL-USDT.PERP_XRP-USDT.PERP_480T": 196,
                "SOL-USDT.PERP_XRP-USDT.PERP_720T": 196,
                "SOL-USDT.PERP_XRP-USDT.PERP_1440T": 196,
                "SOL-USDT.PERP_DOGE-USDT.PERP_5T": 197,
                "SOL-USDT.PERP_DOGE-USDT.PERP_15T": 197,
                "SOL-USDT.PERP_DOGE-USDT.PERP_30T": 197,
                "SOL-USDT.PERP_DOGE-USDT.PERP_60T": 197,
                "SOL-USDT.PERP_DOGE-USDT.PERP_120T": 198,
                "SOL-USDT.PERP_DOGE-USDT.PERP_240T": 198,
                "SOL-USDT.PERP_DOGE-USDT.PERP_480T": 198,
                "SOL-USDT.PERP_DOGE-USDT.PERP_720T": 198,
                "SOL-USDT.PERP_DOGE-USDT.PERP_1440T": 198,
                "XRP-USDT.PERP_DOGE-USDT.PERP_5T": 199,
                "XRP-USDT.PERP_DOGE-USDT.PERP_15T": 199,
                "XRP-USDT.PERP_DOGE-USDT.PERP_30T": 199,
                "XRP-USDT.PERP_DOGE-USDT.PERP_60T": 199,
                "XRP-USDT.PERP_DOGE-USDT.PERP_120T": 200,
                "XRP-USDT.PERP_DOGE-USDT.PERP_240T": 200,
                "XRP-USDT.PERP_DOGE-USDT.PERP_480T": 200,
                "XRP-USDT.PERP_DOGE-USDT.PERP_720T": 200,
                "XRP-USDT.PERP_DOGE-USDT.PERP_1440T": 200
            }

    assert mleg_config == { # MAKE SURE TO USE PARAMS IN ACCRODANCE WITH SYMBOL CHECKS IN `clients/vaisakha_som/trading_app/trading_utils.py `
        "BTC_ETH_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_5T_LONG": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_5T_SHORT": {
            "duration": 30,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_15T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_15T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_30T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_30T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_60T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_60T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_120T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_120T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_240T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_240T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_480T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_480T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_720T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_720T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_1440T_LONG": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_1440T_SHORT": {
            "duration": 60,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 1.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_ETH_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_SOL_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_XRP_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "BTC_DOGE_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_SOL_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_XRP_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "ETH_DOGE_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_XRP_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "SOL_DOGE_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_5T_15T_30T_60T_RestartOrder": {
            "duration": 180,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        },
        "XRP_DOGE_120T_240T_480T_720T_1440T_RestartOrder": {
            "duration": 300,
            "engine_passiveness": 0.04,
            "schedule_discretion": 0.5,
            "exposure_tolerance": 1.0,
            "alpha_tilt": 0.0,
            "strategy_params": {
                "active_limit": True
            }
        }
    }


