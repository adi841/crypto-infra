import hjson


def pairs_weight_intervals_check(pairs_weight_intervals):
    assert pairs_weight_intervals == [
                    [0.000, 0.375, [3, 1]],
                    [0.375, 0.75, [2, 1]],
                    [0.75, 1.25, [1, 1]],
                    [1.25, 1.75, [2, 3]],
                    [1.75, 2.5, [1, 2]],
                    [2.5, 3.5, [1, 3]],
                    [3.5, 4.5, [1, 4]],
                    [4.5, 5.5, [1, 5]],
                    [5.5, 6.5, [1, 6]],
                    [6.5, 7.5, [1, 7]],
                    [7.5, 8.5, [1, 8]],
                    [8.5, 9.5, [1, 9]],
                    [9.5, 10.5, [1, 10]]
                ], "Pairs weight intervals is not correct"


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


def checks_phalguna_mangal_config(filepath, branch):
    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        exec_config = config['execution_config']
        fix_config = exec_config['fix_config']
        exec_parameters = exec_config['execution_parameters']
        data_config = config['data_config']
        signal_mismatch_config = config['signal_mismatch_config']
        signal_gen_config = config['signal_gen_config']
        pairs_weight_intervals = config['pairs_weight_intervals']

        assert exec_config['client_id'] == 2, "Client ID is not correct"
        assert exec_config['num_workers'] > 0, "Number of workers is not correct"
        assert 3 <= exec_config["max_data_missing"] <= 4, "Max data missing is not correct"
        assert exec_config["atr_lookback"] == 5, "ATR lookback is not correct"
        assert exec_config["ratio_round_decimal"] == 10, "Ratio round decimal is not correct"
        assert exec_config["error_state_timeout"] <= 300, "Error state timeout is not correct"

        assert fix_config["reset_seq_num"] == True, "Reset sequence number is not correct"
        assert fix_config["conn_timeout"] < 180, "Reset sequence number is not correct"

    if branch == "main":
        assert exec_config['exchange'] == ['CME'], "Exchange is not correct"
        assert exec_config['zmq_config']['zmq_server'] == "ipc:///tmp/execution_server_0", "ZMQ client dict is not correct" 
        assert exec_config['zmq_config']['zmq_pubsub'] == "ipc:///tmp/instrument_status_publisher", "ZMQ pub-sub socket not correct" 

        assert exec_config['fix_config']['on_behalf_id'] == "SSaurabh", "On behalf ID is not correct"
        assert exec_config['fix_config']['fix_xml'] == "/data/execution_engine/clients/phalguna_mangal/fixapp/TT-FIX44.xml", "FIX XML is not correct"
        assert exec_config['fix_config']['fix_cfg_or'] == "/data/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_or.cfg", "FIX config is not correct"
        assert exec_config['fix_config']['fix_cfg_recovery'] == "/data/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_recov.cfg", "FIX config is not correct"
        assert exec_config['fix_config']['fix_cfg_dc'] == "/data/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_drop.cfg", "FIX config is not correct"
       
    elif branch in ["dev", "uat"]:
        assert exec_config['zmq_config']['zmq_server'] == "ipc:///tmp/execution_server_0", "ZMQ client dict is not correct" 
        assert exec_config['zmq_config']['zmq_pubsub'] == "ipc:///tmp/instrument_status_publisher", "ZMQ pub-sub socket not correct" 

        assert exec_config['fix_config']['on_behalf_id'] == "SSaurabh", "On behalf ID is not correct"
        assert exec_config['fix_config']['fix_xml'] == "/home/ubuntu/execution_engine/clients/phalguna_mangal/fixapp/TT-FIX44.xml", "FIX XML is not correct"
        assert exec_config['fix_config']['fix_cfg_or'] == "/home/ubuntu/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_or.cfg", "FIX config is not correct"
        assert exec_config['fix_config']['fix_cfg_recovery'] == "/home/ubuntu/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_recov.cfg", "FIX config is not correct"
        assert exec_config['fix_config']['fix_cfg_dc'] == "/home/ubuntu/execution_engine/clients/phalguna_mangal/fixapp/fix_cfgs/fix_conf_drop.cfg", "FIX config is not correct"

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

    ## EXECUTION PARAMETERS CHECKS
    assert 0 < exec_parameters["limit_price_check_threshold"] <= 0.0005, "Limit price check threshold is not correct"
    assert 30 <= exec_parameters["max_ltp_time_diff"] <= 300, "Max LTP time diff is not correct"
    assert 600 <= exec_parameters["market_open_diff"] <= 900, "Market open diff is not correct"
    assert 5 <= exec_parameters["order_dict_update_interval"] <= 30, "Order dict update interval is not correct"
    assert 0 < exec_parameters["sec_sleep_15_mins"] <= 5, "Sleep interval is not correct"
    assert 0.0001 <= exec_parameters["x_bps_away_market"] <= 0.001, "Market price offset is not correct"
    assert 5 <= exec_parameters["orders_dict_copy_interval"] <= 30, "Orders dict copy interval is not correct"
    assert 5 <= exec_parameters["pair_aggressive_market_order_interval"] <= 20, "Pair aggressive market order interval is not correct"
    assert 1 <= exec_parameters["pair_aggressive_market_order_count"] <= 5, "Pair aggressive market order count is not correct"
    assert 0.05 <= exec_parameters["min_gap_order_check"] <= 0.5, "Min gap order check is not correct"
    assert 1 <= exec_parameters["order_obj_try_except_sleep_time"] <= 10, "Order object try-except sleep time is not correct"
    assert 1 <= exec_parameters["order_obj_try_except_max_count"] <= 5, "Order object try-except max count is not correct"
    assert 1 <= exec_parameters["redis_check_interval"] <= 10, "Redis check interval is not correct"
    assert 15 <= exec_parameters["max_qsize"] <= 100, "Redis check interval is not correct"

    ## signal gen config checks
    signal_gen_config['lookback_days'] == 365, "Lookback days is not correct"

    ##
    if branch == "main":
        assert signal_gen_config['zmq_signal_broker_receiver'] == "ipc:///tmp/trades_receiver", "ZMQ broker is not correct"
        assert signal_gen_config['zmq_data'] == "ipc:///tmp/data_router", "ZMQ data is not correct"
        assert exec_config['zmq_signal_broker_distributor'] == "ipc:///tmp/trades_distributor", "ZMQ broker is not correct"
    
    elif branch in ["dev", "uat"]:
        assert signal_gen_config['zmq_signal_broker_receiver'] == "ipc:///tmp/trades_receiver", "ZMQ broker is not correct"
        assert signal_gen_config['zmq_data'] == "ipc:///tmp/data_router", "ZMQ data is not correct"

        assert exec_config['zmq_signal_broker_distributor'] == "ipc:///tmp/trades_distributor", "ZMQ broker is not correct"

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
    assert exec_config['zmq_signal_broker_distributor'] != signal_gen_config['zmq_signal_broker_receiver'], "ZMQ broker is not correct"
    assert exec_config['zmq_data'] == signal_gen_config['zmq_data'], "ZMQ data is not correct"
    assert exec_config['data_socket_timeout'] > 30, "Data socket timeout is not correct"
    assert exec_config['signal_socket_timeout'] > 100, "Heartbeat interval is not correct"
    assert exec_config['signal_quota'] > 5, "Signal quota is not correct"
    assert exec_config['signal_ack_timeout'] > 30, "Signal ack timeout is not correct"
    assert exec_config['signal_resend_limit'] < 3, "Signal resend limit is not correct"
    assert 10 > exec_config['initial_process_count'] > 0, "Initial process count is not correct"

    assert signal_gen_config["time_zone"] == "America/New_York", "Time zone is not correct"
    assert signal_gen_config["offset"] == "18:00:00", "Offset is not correct"

    ## SIGNAL MISMATCH CONFIG CHECKS
    signal_mismatch_config_check(signal_mismatch_config["single_asset"]["breakout"], "single_asset", "breakout")
    signal_mismatch_config_check(signal_mismatch_config["single_asset"]["reversal"], "single_asset", "reversal")
    signal_mismatch_config_check(signal_mismatch_config["pairs"]["breakout"], "pairs", "breakout")
    signal_mismatch_config_check(signal_mismatch_config["pairs"]["reversal"], "pairs", "reversal")    

    ##
    pairs_weight_intervals_check(pairs_weight_intervals) 