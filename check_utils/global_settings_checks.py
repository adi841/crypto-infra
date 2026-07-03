import hjson


def checks_global_settings(filepath, branch):

    with open(filepath, 'r') as f:
        config = hjson.load(f)
        logging_config = config['logging_config']
        db_config = config['db_config']
        signal_broker_config = config['signal_broker_config']
        # execution_ipc_config = config['execution_ipc_config']
        socket_config = config['socket_config']
        data_server_config = config['data_server_config']
        db_cluster = config['db_cluster']
        execution_server = config['execution_server']
        coroutine_config = config['coroutine_timeout_config']
        misc_global_static_config = config['misc_global_static_config']

    ##
    assert logging_config['logfile_path'] == "logging_files/", "Logfile path is not correct"
    assert logging_config['log_level'] == "DEBUG", "Log level is not correct"
    assert logging_config['file_level'] == "DEBUG", "File level is not correct"
    assert logging_config['print_level'] == "DEBUG", "Print level is not correct"
    assert logging_config['backup_count'] == 7, "Backup count is not correct"
    assert logging_config['when_roll'] == "midnight", "When roll is not correct"

    ##
    if branch == "main":
        assert db_config["magha"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config["phalguna"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config['database'] == "tsdb"
    
    elif branch == "dev":
        assert db_config["magha"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config["phalguna"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config['database'] == "tsdb"
    
    elif branch == "uat":
        # assert db_config["magha"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config["phalguna"]['host'] == "127.0.0.1", "DB host is not correct"
        assert db_config['database'] == "uat_tsdb"


    assert db_config['user'] == "tsdbadmin", "DB user is not correct"
    assert db_config['port'] == "6432"
    assert db_config['min_conn'] == 1
    assert db_config['max_conn'] == 4
    assert db_config['max_inactive_connection_lifetime'] == 30
    assert 300 <= db_config['max_queries'] <= 2000

    ##
    # if branch == "main":
    #     assert signal_broker_config['trades_receiver'] == "ipc://@trades_receiver", "Signal router is not correct"
    #     assert signal_broker_config['trades_distributor'] == "ipc://@trades_distributor", "Execution router is not correct"

    # elif branch in ["dev", "uat"]:
    #     assert signal_broker_config['trades_receiver'] == "ipc://@trades_receiver", "Signal router is not correct"
    #     assert signal_broker_config['trades_distributor'] == "ipc://@trades_distributor", "Execution router is not correct"

    #     # assert signal_broker_config['trades_receiver'] == "tcp://*:6655", "Signal router is not correct"
    #     # assert signal_broker_config['trades_distributor'] == "tcp://*:5566", "Execution router is not correct"

    # assert signal_broker_config['instruction_receiver'] == "ipc://@broker_instruction_receiver", "Panic socket is not correct"
    assert signal_broker_config['heartbeat_interval'] > 100, "Heartbeat interval is not correct"
    assert signal_broker_config['dealer_timeout'] > 100, "Dealer timeout is not correct"

    for num, socket_dict in socket_config.items():
        assert socket_dict['trades_receiver'] == f"ipc://@trades_receiver_{num}", f"Trades receiver is not correct: {socket_dict['trades_receiver']}"
        # assert socket_dict['trades_distributor'] == f"ipc://@trades_distributor_{num}", f"Trades distributor is not correct: {socket_dict['trades_distributor']}"
        # assert socket_dict['broker_instruction_receiver'] == f"ipc://@broker_instruction_receiver_{num}", f"Instruction receiver is not correct: {socket_dict['instruction_receiver']}"
        assert socket_dict['trades_forwarder'] == f"ipc://@trades_forwarder_{num}", f"Trades forwarder is not correct: {socket_dict['trades_forwarder']}"
        assert socket_dict['data_pubsub'] == f"ipc://@data_pubsub_{num}", f"Data pubsub is not correct: {socket_dict['data_pubsub']}"
        assert socket_dict['request_reply'] == f"ipc://@request_reply_{num}", f"Request reply is not correct: {socket_dict['request_reply']}"
        assert socket_dict['push_pull'] == f"ipc://@push_pull_{num}", f"Push pull is not correct: {socket_dict['push_pull']}"
        assert socket_dict['execution_instruction_receiver'] == f"ipc://@execution_instruction_receiver_{num}", f"Execution instruction receiver is not correct: {socket_dict['execution_instruction_receiver']}"
        assert socket_dict['redis_queue'] == f"redis_dump_queue_{num}", f"Redis queue is not correct: {socket_dict['redis_queue']}"
        
    ##
    # assert execution_ipc_config['trades_forwarder'] == "ipc://@trades_forwarder", "Signal forwarder is not correct"
    # assert execution_ipc_config['data_pubsub'] == "ipc://@data_pubsub", "Data pubsub is not correct"
    # assert execution_ipc_config['request_reply'] == "ipc://@request_reply", "Request reply is not correct"
    # assert execution_ipc_config['push_pull'] == "ipc://@push_pull", "Push pull is not correct"
    # assert execution_ipc_config['instruction_receiver'] == "ipc://@execution_instruction_receiver", "Instruction receiver is not correct"

    ##
    assert data_server_config['data_router'] == "ipc://@data_router", "Data router is not correct"
    assert data_server_config["lookback_bars"] <= 15, "Lookback bars is not correct"

    ##
    assert 3 < db_cluster['init_threads'] < 10, "Init threads is not correct"
    assert 3600 < db_cluster['respawn_interval'] < 96400, "Init threads is not correct"
    assert 300 < db_cluster['respawn_gap'] < 1800, "Init threads is not correct"
    assert db_cluster['polling_interval'] > 0.1, "Polling interval is not correct"
    assert 3 < db_cluster['deque_size'] < 50, "Deque size is not correct"
    assert 2 < db_cluster['write_data_frequency'] < 10, "Write data frequency is not correct"
    # assert 300 <= db_cluster["queue_error_ttl"] <= 1200, "Queue error TTL is not correct"
    for log_level in ['warning', 'error', 'critical', "unknown"]:
        assert db_cluster["queue_error_ttl_config"][log_level] >= 0, "Queue error TTL is not correct"

    if branch == "main":
        assert db_cluster["magha"]['db_cluster_host'] == "tcp://127.0.0.1:7777", "DB cluster host is not correct"
        assert db_cluster["phalguna"]['db_cluster_host'] == "tcp://127.0.0.1:7777", "DB cluster host is not correct"
        assert db_cluster['db_cluster_router'] == "tcp://*:7777", "DB cluster router is not correct"
    
    elif branch in ["dev", "uat"]:
        # assert db_cluster["magha"]['db_cluster_host'] == "tcp://52.76.13.192:7777", "DB cluster host is not correct"
        assert db_cluster["phalguna"]['db_cluster_host'] == "tcp://127.0.0.1:7777", "DB cluster host is not correct"
        assert db_cluster['db_cluster_router'] == "tcp://*:7777", "DB cluster router is not correct"

    ##
    assert execution_server['0'] == "ipc://@execution_server_0", "ZMQ server is not correct"
    assert execution_server["instrument_status_publisher"] == "ipc://@instrument_status_publisher", "Instrument status publisher is not correct"

    ##
    assert coroutine_config['socket_recv_timeout'] <= 30, "Socket timeout is not correct"
    assert coroutine_config['periodic_task_timeout'] <= 100, "Heartbeat interval is not correct"

    ##
    assert misc_global_static_config['backtest_duration_minutes'] >= 10, "ZMQ client timeout is not correct"
    assert misc_global_static_config['backtest_sleep_minutes'] >= 10, "ZMQ client timeout is not correct" 