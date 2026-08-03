
import pandas as pd
import datetime as dt
import sys; sys.path.append('..')

from shared_codes.utils.config_utils import connect_postgre

import warnings
warnings.filterwarnings("ignore")

##
conn, cursor = connect_postgre(db_user='tsdbadmin')


def get_current_trades_models_breakout(coin, end_time=None):
    query_ = f""" select * from submodel_parameters where model_parameters->>'strategy_name' = 'breakout' and model_parameters->>'is_live' = '1'
                and model_parameters->>'coin' = '{coin}'; """

    cursor.execute(query_)
    records = cursor.fetchall()
    parent_trading_models = [record['parent_trading_model'] for record in records]
    parent_trading_models_tup = tuple(parent_trading_models)

    if end_time is None:
        end_time = dt.datetime.utcnow() + dt.timedelta(hours=1)

    ##
    bk_signals = f"""
                SELECT *
            FROM (
                SELECT *,
                    ROW_NUMBER() OVER (PARTITION BY parent_trading_model ORDER BY signal_floor_time DESC) AS row_num
                FROM backtest_signals
                WHERE parent_trading_model IN {parent_trading_models_tup} AND signal_floor_time <= '{end_time}'
            ) AS ranked
            WHERE row_num = 1;
    """
    live_signals = f"""
                SELECT *
            FROM (
                SELECT *,
                    ROW_NUMBER() OVER (PARTITION BY parent_trading_model ORDER BY signal_floor_time DESC) AS row_num
                FROM live_signals
                WHERE parent_trading_model IN {parent_trading_models_tup} AND signal_floor_time <= '{end_time}'
            ) AS ranked
            WHERE row_num = 1;
    """
    bk_signals_df = pd.read_sql(bk_signals, conn)
    live_signals_df = pd.read_sql(live_signals, conn)
    live_signals_df = live_signals_df[["signal_floor_time", "parent_trading_model", "signal", "price", "is_tp_sl"]]

    bk_signals_df = bk_signals_df[bk_signals_df['signal'] != 0]
    live_signals_df = live_signals_df[live_signals_df['signal'] != 0]

    print("Backtest Signals")
    print(bk_signals_df)

    print("\n\nLive Signals")
    print(live_signals_df)


if __name__ == '__main__':
    end_date = dt.datetime(2025, 12, 2, 2, 0)
    get_current_trades_models_breakout('ES', end_time=end_date)
