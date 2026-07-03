import hjson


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


def checks_chaitra_som_config(filepath, branch):
    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        exec_config = config['execution_config']
        data_config = config['data_config']
        # signal_mismatch_config = config['signal_mismatch_config']
        # signal_gen_config = config['signal_gen_config']

        assert exec_config['client_id'] == 3, "Client ID is not correct"
        assert exec_config['num_workers'] > 0, "Number of workers is not correct"
        assert 3 <= exec_config["max_data_missing"] <= 4, "Max data missing is not correct"
        assert exec_config["ratio_round_decimal"] == 10, "Ratio round decimal is not correct"
        assert exec_config["error_state_timeout"] <= 300, "Error state timeout is not correct"
        assert exec_config['exchange'] == ['OKX'], "Exchange is not correct"

    if branch == "main":
        assert exec_config["base_rest_url"] == "https://app.tread.fi", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://app.tread.fi", "Base ws url is not correct"
       
    elif branch in ["dev", "uat"]:
        assert exec_config["base_rest_url"] == "https://api.demo.kemettrading.com", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://api.demo.kemettrading.com", "Base ws url is not correct"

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
    # assert exec_config['zmq_signal_broker_distributor'] != signal_gen_config['zmq_signal_broker_receiver'], "ZMQ broker is not correct"
    # assert exec_config['zmq_data'] == signal_gen_config['zmq_data'], "ZMQ data is not correct"
    assert exec_config['data_socket_timeout'] > 30, "Data socket timeout is not correct"
    assert exec_config['signal_socket_timeout'] > 100, "Heartbeat interval is not correct"
    assert exec_config['signal_quota'] > 5, "Signal quota is not correct"
    assert exec_config['signal_ack_timeout'] > 30, "Signal ack timeout is not correct"
    assert exec_config['signal_resend_limit'] < 3, "Signal resend limit is not correct"
    assert 10 > exec_config['initial_process_count'] > 0, "Initial process count is not correct"

    ## signal gen config checks
    # assert signal_gen_config['lookback_days'] == 365, "Lookback days is not correct"

    # assert signal_gen_config["time_zone"] == "UTC", "Time zone is not correct"
    # assert signal_gen_config["offset"] == "00:00:00", "Offset is not correct"

    ## SIGNAL MISMATCH CONFIG CHECKS
    # signal_mismatch_config_check(signal_mismatch_config["single_asset"]["breakout"], "single_asset", "breakout")
    # signal_mismatch_config_check(signal_mismatch_config["single_asset"]["reversal"], "single_asset", "reversal")
    # signal_mismatch_config_check(signal_mismatch_config["pairs"]["breakout"], "pairs", "breakout")
    # signal_mismatch_config_check(signal_mismatch_config["pairs"]["reversal"], "pairs", "reversal")    


def checks_chaitra_som_execution_params(filepath, branch):
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        mleg_config = config['mleg']
    
    ##
    assert mleg_config == {
            "BTC-USDT.PERP_ETH-USDT.PERP_5T_BREAKOUT_LONG": {
                "maxFillDifference": 0.01,
                "spreadPriceTarget": "MID",
                "quoteStartDuration": 0,
                "strategyId": "68147ae8f1781b79da919a15",
                "max_show_size": 0.1, # 10% of the total size. While sending placing, this will be converted to qty.
                "min_show_size": 0.01, # 1% of the total size. While sending placing, this will be converted to qty.
                "timeLimit": 60, # in seconds
                "twapConfigs": [
                    {
                        "relativeProgress": -100,
                        "type": "CROSS",
                        "edge": -1,
                        "unit": "TICKS",
                        "target": "ASK"
                    },
                    {
                        "relativeProgress": 0,
                        "type": "CHASE",
                        "target": "MID",
                        "edge": 2,
                        "unit": "TICKS"
                    },
                ]

            },
            "BTC-USDT.PERP_ETH-USDT.PERP_5T_BREAKOUT_SHORT": {
                "maxFillDifference": 0.01,
                "spreadPriceTarget": "MID",
                "quoteStartDuration": 0,
                "strategyId": "68147ae8f1781b79da919a15",
                "max_show_size": 0.1, # 10% of the total size. While sending placing, this will be converted to qty.
                "min_show_size": 0.01, # 1% of the total size. While sending placing, this will be converted to qty.
                "timeLimit": 60, # in seconds
                "twapConfigs": [
                    {
                        "relativeProgress": -100,
                        "type": "CROSS",
                        "edge": -1,
                        "unit": "TICKS",
                        "target": "ASK"
                    },
                    {
                        "relativeProgress": 0,
                        "type": "CHASE",
                        "target": "MID",
                        "edge": 2,
                        "unit": "TICKS"
                    },
                ]
            },
        }