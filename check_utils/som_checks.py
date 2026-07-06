import hjson


def checks_som_config(filepath, branch):

    ##
    with open(filepath, 'r') as f:
        config = hjson.load(f)
        signal_gen_config = config['SIGNAL_GEN_CONFIG']
        execution_config = config['EXECUTION_CONFIG']

    ##
    assert signal_gen_config['time_offset'] >= 0, "Time offset is not correct"
    assert signal_gen_config['lookback_days'] == 125, "Lookback days is not correct"

    if branch == "main":
        assert signal_gen_config['zmq_signal_broker_receiver'] == "tcp://18.177.25.102:6655", "ZMQ broker is not correct"
        assert signal_gen_config['zmq_data'] == "tcp://45.77.132.196:6666", "ZMQ data is not correct"

        assert execution_config['zmq_signal_broker_distributor'] == "tcp://18.177.25.102:5566", "ZMQ broker is not correct"
        assert execution_config['zmq_signal_broker_distributor'].split(":")[-1] == "5566", "ZMQ broker port is not correct"
        assert execution_config['zmq_data'] == "tcp://18.177.25.102:6666", "ZMQ data is not correct"
    
    elif branch in ["dev", "uat"]:
        assert signal_gen_config['zmq_signal_broker_receiver'] == "tcp://52.76.13.192:6655", "ZMQ broker is not correct"
        assert signal_gen_config['zmq_data'] == "tcp://52.76.13.192:6666", "ZMQ data is not correct"

        assert execution_config['zmq_signal_broker_distributor'] == "tcp://52.76.13.192:5566", "ZMQ broker is not correct"
        assert execution_config['zmq_signal_broker_distributor'].split(":")[-1] == "5566", "ZMQ broker port is not correct"
    
    ##
    assert execution_config['zmq_signal_broker_distributor'] != signal_gen_config['zmq_signal_broker_receiver'], "ZMQ broker is not correct"
    assert execution_config['data_socket_timeout'] > 30, "Data socket timeout is not correct"
    assert execution_config['signal_socket_timeout'] > 100, "Heartbeat interval is not correct"
    assert execution_config['signal_quota'] > 5, "Signal quota is not correct"
    assert execution_config['signal_ack_timeout'] > 30, "Signal ack timeout is not correct"
    assert execution_config['signal_resend_limit'] < 3, "Signal resend limit is not correct"
    assert 10 > execution_config['initial_process_count'] > 0, "Initial process count is not correct" 