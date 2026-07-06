
import hjson
import os

##
def checks_magha_som_config(filepath, branch):
    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        exec_config = config['execution_config']
        data_config = config['data_config']
        # signal_mismatch_config = config['signal_mismatch_config']
        signal_gen_config = config['signal_gen_config']

    ##
    assert exec_config['client_id'] == 1, "Client ID is not correct"
    assert exec_config['num_workers'] < 3, "Number of workers is not correct"
    assert 1 < exec_config['num_binance_websockets'] <= 5, "Number of binance websockets is not correct"
    assert 3 <= exec_config["max_data_missing"] <= 4, "Max data missing is not correct"
    assert exec_config["ratio_round_decimal"] == 10, "Ratio round decimal is not correct"
    assert exec_config["error_state_timeout"] <= 300, "Error state timeout is not correct"
    assert exec_config['exchange'] == ['binance'], "Exchange is not correct"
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
        assert exec_config["base_rest_url"] == "https://v58uqj12o1.tuntsehc.treadfi.com", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://v58uqj12o1.tuntsehc.treadfi.com", "Base ws url is not correct"
       
    elif branch in ["dev", "uat"]:
        assert exec_config["base_rest_url"] == "https://testnet.app.tread.fi", "Base rest url is not correct"
        assert exec_config["base_ws_url"] == "wss://testnet.app.tread.fi", "Base ws url is not correct"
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
    
    ##
    # socket_config
    for strategy_name, strategy_dict in signal_gen_config["coin_param"].items():
        for asset_key, asset_signal_gen_dict in strategy_dict.items():
            assert str(asset_signal_gen_dict["socket_key"]) in socket_config, "Socket key is not correct"

    ## New-sleeve checks: bands (user-assigned), sleeve_config paths, per-sleeve costs.
    ## The DB (submodel_parameters) is the source of truth for parent ids; the config's
    ## start_parent_id / model_process_dict declare them for ops and are asserted
    ## in-band here (live processes assert config == DB at boot).
    NEW_SLEEVE_BANDS = {
        "directional_momentum": 10000001,
        "pair_relative_value": 30000001,
        "pair_momentum": 40000001,
        "pair_lead_lag": 50000001,
    }
    sleeve_config = signal_gen_config["sleeve_config"]
    for sleeve_name, band_start in NEW_SLEEVE_BANDS.items():
        assert sleeve_name in signal_gen_config["coin_param"], f"coin_param missing {sleeve_name}"
        assert sleeve_name in signal_gen_config["parameter_config"]["fixed_cost"], f"fixed_cost missing {sleeve_name}"
        assert sleeve_name in sleeve_config, f"sleeve_config missing {sleeve_name}"
        assert sleeve_config[sleeve_name]["params_path"].endswith("params.json"), \
            f"sleeve_config[{sleeve_name}] params_path is not a params.json path"

        all_ids = []
        for asset_key, unit in signal_gen_config["coin_param"][sleeve_name].items():
            assert band_start <= unit["start_parent_id"] < band_start + 10000000, \
                f"{sleeve_name} {asset_key} start_parent_id outside band: {unit['start_parent_id']}"
            stream_ids = unit["model_process_dict"]["0"]
            assert min(stream_ids) == unit["start_parent_id"], \
                f"{sleeve_name} {asset_key} model_process_dict does not start at start_parent_id"
            all_ids += stream_ids
        assert len(all_ids) == len(set(all_ids)), f"{sleeve_name} has duplicate stream ids"


def checks_magha_som_execution_params(filepath, branch):
    """Structural checks for the SUFFIX-LESS magha exec-params scheme: one mleg block
    per PAIR (no TF/side suffixes), one sleg block per BARE ASSET (directional_momentum
    singles), constant algo values, empty exec_type-6 mapping.
    Cross-file equality between the mleg/sleg keys and exec_params.yaml
    EXEC_PARAMS.MAGHA_SOM order_names (pairs_init_exec_1 -> mleg, sa_init_exec_1 -> sleg)
    is asserted by db_scripts/client_state/magha_som_db_state.py before any DB load."""
    with open(filepath, 'r') as f:
        config = hjson.load(f)

    assert set(config.keys()) == {"grouping_order_params", "init_order_params", "mleg", "sleg"}, \
        f"Unexpected top-level keys: {sorted(config.keys())}"

    ## grouping params
    grouping = config['grouping_order_params']
    assert 0 < grouping['grouping_order_interval'] <= 60, "Grouping order interval is not correct"
    assert grouping['grouping_order_offset'] < grouping['grouping_order_interval'], "Grouping order offset is not correct"
    assert grouping['order_update_interval'] < 5, "Order update interval is not correct"

    ## init_order_params: present for lane boot, mapping empty until a sleeve uses exec_type 6
    init_order_params = config['init_order_params']
    assert list(init_order_params['key']) == ["coin1", "coin2"], "Init order params key is not correct"
    assert dict(init_order_params['trading_pair_param_mapping']) == {}, \
        "trading_pair_param_mapping must stay empty (no exec_type 6 sleeve)"

    ## mleg: exactly the 19-pair magha universe (pair_lead_lag order), constant values
    MAGHA_PAIRS = ["BTC_SOL", "BTC_XRP", "BTC_DOGE", "BTC_ADA", "BTC_AVAX", "BTC_LINK",
                   "BTC_BNB", "BTC_DOT", "BTC_UNI", "ETH_SOL", "ETH_XRP", "ETH_DOGE",
                   "ETH_ADA", "ETH_AVAX", "ETH_LINK", "ETH_BNB", "ETH_DOT", "ETH_UNI",
                   "BTC_ETH"]
    MAGHA_COINS = {"BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "AVAX", "LINK", "BNB", "DOT", "UNI"}
    ## coin_param order of magha_som_config.hjson directional_momentum -- the 11 DM singles
    MAGHA_DM_ASSETS = ["BTC", "ETH", "AVAX", "BNB", "UNI", "DOT", "SOL", "LINK", "XRP", "ADA", "DOGE"]

    def _check_algo_block(order_name, block):
        assert set(block.keys()) == {"duration", "engine_passiveness", "schedule_discretion",
                                     "exposure_tolerance", "alpha_tilt", "strategy_params"}, \
            f"Unexpected exec-param fields for {order_name}: {sorted(block.keys())}"
        assert block['duration'] == 60, f"Duration is not 60 for {order_name}"
        assert block['engine_passiveness'] == 0.04, f"Engine passiveness is not correct for {order_name}"
        assert block['schedule_discretion'] == 0.5, f"Schedule discretion is not correct for {order_name}"
        assert block['exposure_tolerance'] == 1.0, f"Exposure tolerance is not correct for {order_name}"
        assert block['alpha_tilt'] == 0.0, f"Alpha tilt is not correct for {order_name}"
        assert dict(block['strategy_params']) == {"active_limit": True}, \
            f"Strategy params are not correct for {order_name}"

    mleg = config['mleg']
    assert list(mleg.keys()) == MAGHA_PAIRS, "mleg keys do not match the 19-pair magha universe"
    for order_name, block in mleg.items():
        coin1, coin2 = order_name.split("_")
        assert coin1 in MAGHA_COINS and coin2 in MAGHA_COINS and coin1 != coin2, \
            f"Order name is not a valid pair: {order_name}"
        _check_algo_block(order_name, block)

    ## sleg: exactly the 11 directional_momentum single assets, coin_param order, constant values
    assert set(MAGHA_DM_ASSETS) == MAGHA_COINS, "DM asset list must equal the magha coin universe"
    sleg = config['sleg']
    assert list(sleg.keys()) == MAGHA_DM_ASSETS, "sleg keys do not match the 11-asset DM universe"
    for order_name, block in sleg.items():
        ## bare-asset keys keep the mleg/sleg keyspaces provably disjoint (order_key lookups
        ## on the trading side fall through mleg -> sleg and must never collide)
        assert "_" not in order_name, f"sleg keys must be bare assets (no pair separator): {order_name}"
        _check_algo_block(order_name, block)
