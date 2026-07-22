import pandas as pd
import numpy as np
import psycopg2
import json
from tqdm import tqdm
import argparse
from os.path import dirname, abspath
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--type", help="sa_breakout/sa_reversal/momentum/pair_breakout/pair_breakout_median/pair_reversal_vol_target/pair_reversal2/directional_momentum/pair_relative_value/pair_momentum/pair_lead_lag", required=True, type=str, choices=["sa_breakout", "momentum", "pair_breakout", "pair_breakout_median", "sa_reversal", "pair_reversal_vol_target", "pair_reversal2", "directional_momentum", "pair_relative_value", "pair_momentum", "pair_lead_lag"])
parser.add_argument("--file", help="file_path", required=True, type=str)
parser.add_argument("--asset_class", help="asset_class", required=True, type=str, choices=["som", "mangal"])

# RUN DIR: /home/ubuntu/crypto-infra/db_scripts
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_strat_params.py --type breakout --file /home/ubuntu/live_trading_models/strat_params. --asset_class som
# cd /home/ubuntu/crypto-infra/db_scripts; python dump_strat_params.py --type momentum --file /home/ubuntu/live_trading_models/strat_params.csv  --asset_class som

args = parser.parse_args()
import sys; sys.path.append("../")

from shared_codes.utils.config_utils import get_db_params
from utils_params_dump import common_checks, all_checks_breakout_mangal, get_dump_dict_breakout_mangal, all_checks_breakout_som, get_dump_dict_breakout_som, all_checks_momentum_som, get_dump_dict_momentum_som
from utils_params_dump import all_checks_reversal_vol_target_som, get_dump_dict_pairs_reversal_vol_target_som, all_checks_breakout_mangal_pairs, get_dump_dict_breakout_som_median, all_checks_breakout_median_som
from utils_params_dump import all_checks_reversal_mangal, get_dump_dict_reversal_mangal, all_checks_reversal2_som, get_dump_dict_pairs_reversal2_som
from utils_params_dump import all_checks_directional_momentum_som, get_dump_dict_directional_momentum_som, all_checks_pair_relative_value_som, get_dump_dict_pairs_relative_value_som
from utils_params_dump import all_checks_pair_momentum_som, get_dump_dict_pairs_momentum_som, all_checks_pair_lead_lag_som, get_dump_dict_pairs_lead_lag_som

db_params = get_db_params()
conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host, port=db_params.port, database=db_params.database)
cur = conn.cursor()

if args.asset_class == "som":
    if args.type == "breakout":
        raise ValueError("Not implemented")
        RENAME_COL_DICT = {"bband/kc_sigma": "std", "without_ma": "no_ma", "strategy": "strategy_id", "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'no_ma', 'is_live']
        COL_LS = ['parent_stratid', 'coin', 'pb', 'sl', 'std', 'agg_time', 'ma1', 'ma2', 'rsi_sigma', 'atr_min', 'atr_max', 'market', "bb_lookback", 'rsi_lookback', 'bb_lim', 'rsi_lim', 'long_short', 'no_ma', \
                "market_ma1", "market_ma2", "frama_fast_fast_ma", "frama_fast_slow_ma", "frama_fast_malength", "frama_slow_fast_ma", "frama_slow_slow_ma", "frama_slow_malength", 'bb_kc', 'bb_sl', 'strategy_name', 'is_live', \
                "asset_class", "exec_type"]

    elif args.type == "pair_breakout":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback", 'bb_lim', 'market_signal_length_min', 'market_signal_length_max', 'adaptive_atr_period', 
                'sl_atr_period', 'long_short', 'kc_atr_param', 'kc_atr_min', 'kc_atr_max', 'bb_kc', 'strategy_name', 'asset_type', 'mean_median', 'is_live', 'exec_type', 'asset_class']
    
    elif args.type == "pair_breakout_median":
        raise ValueError("Not implemented")
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback", 'bb_lim', "adaptive_atr_period", 
                "market_signal_length_min", "market_signal_length_max", 'sl_atr_period', "long_short", "bb_kc", "kc_atr_param", "kc_atr_min", "kc_atr_max", 
                "mean_median", 'strategy_name', 'is_live', "asset_class", "asset_type", "exec_type"]

    elif args.type == "pair_reversal_vol_target":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback1", "bb_lookback2", 'bb_lim', \
                 "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period", 'sl_atr_period', "atr_sl_mult", \
                "long_short", "kc_atr_param", "kc_atr_min", "kc_atr_max", "local_stop_cap", "local_stop_cap_multiplier", "global_cap", \
                "halflife_param", "lower_unifiedvar_level", "upper_unifiedvar_level", "vol_target", "tradeable_candle_list", \
                "bb_kc", 'strategy_name', 'is_live', "asset_class", "asset_type", "exec_type", "mean_median"]

    elif args.type == "pair_reversal2":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback1", "bb_lookback2", 'bb_lim', \
                 "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period", 'sl_atr_period', "atr_sl_mult", \
                "long_short", "kc_atr_param", "kc_atr_min", "kc_atr_max", "local_stop_cap", "local_stop_cap_multiplier", "global_cap", \
                "bb_kc", 'strategy_name', 'is_live', "asset_class", "asset_type", "exec_type", "mean_median"]

    ## New-sleeve types: the CSVs come from create_signalGEN_params_csv.py, which emits
    ## final lowercase headers — hence RENAME_COL_DICT = {}.
    elif args.type == "directional_momentum":
        RENAME_COL_DICT = {}
        INT_COL_LS = ['parent_stratid', 'is_live', 'tf', 'exec_type', 'fill_window_min',
                      'median_window_bars', 'atr_ewm_span', 'long_vol_ewm_span', 'rv_ewm_span',
                      'zmed_ewm_span', 'zmed_ewm_adjust', 'annualization_days_per',
                      'r_med_win', 'r_pct_minperiods', 'r_lag_days', 'r_state_tf']
        COL_LS = ['parent_stratid', 'coin', 'tf', 'agg_time', 'long_short', \
                'k', 'x', 'z', 'ez', 'tt', 't1', 'dde_base', 'dde_mult', 'annf', \
                'vt_vol_target', 'fixed_cost_per_trade', 'slippage_per_turn', 'fill_window_min', \
                'median_window_bars', 'atr_ewm_span', 'long_vol_ewm_span', 'rv_ewm_span', 'rv_scale', \
                'zmed_ewm_span', 'zmed_ewm_adjust', 'rv_alloc_clip_quantiles', 'rv_alloc_calibration_window', \
                'annualization_days_per', 'r_floor', 'r_slope', 'r_cap', 'r_med_win', 'r_pct_minperiods', \
                'r_lag_days', 'r_state_tf', 'strategy_name', 'asset_class', 'asset_type', 'exec_type', 'is_live']

    elif args.type == "pair_relative_value":
        RENAME_COL_DICT = {}
        INT_COL_LS = ['parent_stratid', 'is_live', 'tf', 'exec_type', 'sizing_vol_ewm_span',
                      'expo_win', 'band_centre_ema_span', 'atr_band_fast_len', 'atr_band_slow_len',
                      'atr_alloc_legacy_len', 'zn_centre_ema_span', 'zn_vol_ewm_span',
                      'zn_smooth_ewm_span', 'skew_n', 'annualization_days_per']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'tf', 'agg_time', 'long_short', \
                'z_entry', 'z_thr', 'nbdev', 'x_atr', 'annf', \
                'vt_vol_target', 'fixed_cost_per_trade', 'slippage_per_leg_per_turn', \
                'sizing_vol_ewm_span', 'sec_mult', 'c_thr', 'sc_clip', \
                'expo_floor', 'expo_slope', 'expo_win', \
                'band_centre_ema_span', 'band_constr', 'atr_band_fast_len', 'atr_band_slow_len', \
                'atr_alloc_legacy_len', 'zn_centre_ema_span', 'zn_vol_ewm_span', 'zn_smooth_ewm_span', \
                'zn_denom_floor', 'zn_projection_fillna', 'skew_n', 'corr_lookbacks', 'med_entry_score', \
                'rv_calibration_window', 'calibration_end', 'annualization_days_per', \
                'strategy_name', 'asset_class', 'asset_type', 'exec_type', 'is_live']

    elif args.type == "pair_momentum":
        RENAME_COL_DICT = {}
        INT_COL_LS = ['parent_stratid', 'is_live', 'tf', 'exec_type', 'median_window_bars',
                      'atr_ewm_span', 'long_vol_ewm_span', 'rv_ewm_span', 'zmed_ewm_span',
                      'zmed_ewm_adjust', 'annualization_days_per', 'r_med_win',
                      'r_pct_minperiods', 'r_lag_days', 'r_state_tf']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'tf', 'agg_time', 'long_short', \
                'k', 'x', 'z', 'ez', 'tt', 't1', 'dde', 'annf', \
                'vt_vol_target', 'grace', 'fixed_cost_per_trade', 'slippage_per_leg_per_turn', \
                'median_window_bars', 'atr_ewm_span', 'long_vol_ewm_span', 'rv_ewm_span', 'rv_scale', \
                'zmed_ewm_span', 'zmed_ewm_adjust', 'rv_alloc_clip_quantiles', 'rv_alloc_calibration_window', \
                'annualization_days_per', 'r_floor', 'r_slope', 'r_med_win', 'r_pct_minperiods', \
                'r_lag_days', 'r_state_tf', 'strategy_name', 'asset_class', 'asset_type', 'exec_type', 'is_live']

    elif args.type == "pair_lead_lag":
        RENAME_COL_DICT = {}
        INT_COL_LS = ['parent_stratid', 'is_live', 'tf', 'exec_type', 'ema_span', 'z_atr_len',
                      'z_ema_len', 'atr_band_fast_len', 'atr_band_slow_len', 'sizing_vol_ewm_span',
                      'sizing_vol_scale_ref_atr_len', 'sec_mode', 'sec_delay_min', 'cooldown_min',
                      'arm_expiry_min', 'arm_always', 'sec_off', 'clock_minutes', 'use_override',
                      'rearm_off', 'annualization_days_per']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'tf', 'agg_time', 'long_short', \
                'nbdev', 'z_thr', 'x_atr', 'c_thr', 'annf', \
                'vt_vol_target', 'fixed_cost_per_trade', 'slippage_per_leg_per_turn', \
                'ema_span', 'z_atr_len', 'z_ema_len', 'entry_z_gate', 'z_projection_fillna', \
                'corr_lookbacks', 'corr_fillna', 'atr_band_fast_len', 'atr_band_slow_len', \
                'sizing_vol_ewm_span', 'sizing_vol_scale_ref_atr_len', 'mult_cap', 'alloc_outer_clip', \
                'sec_mode', 'sec_delay_min', 'cooldown_min', 'arm_expiry_min', 'arm_always', 'sec_off', \
                'clock_minutes', 'use_override', 'rearm_off', 'entry_c_threshold', 'profit_target_tp', \
                'calibration_window', 'calibration_end', 'annualization_days_per', \
                'strategy_name', 'asset_class', 'asset_type', 'exec_type', 'is_live']

    else:
        raise ValueError("Invalid type")

elif args.asset_class == "mangal":
    """
    "bb_length_min", "bb_length_max", "rsi_length_min", "rsi_length_max", "market_signal_length_min", "market_signal_length_max", "rsi_period_min", "rsi_period_max", "adaptive_atr_period",

    rsi_period : to be used in `rsi_tradingview` function
    sl_atr_period, 
    rsi_sl,
    trailing_sl
    
    asset_type: single, pair
    """
    if args.type == "sa_breakout":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin', 'pb', 'sl', 'std', 'agg_time', 'rsi_sigma', 'atr_min', 'atr_max', 'market', "bb_lookback", 'rsi_lookback', 'bb_rsi_lim', \
                "rsi_period", "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period",
                'sl_atr_period', 'bb_sl', "rsi_sl", "long_short", "bb_kc", "kc_atr_param", "kc_atr_min", "kc_atr_max", "rsi_vol_min", "rsi_vol_max", "pb_multiplier", "alert_level", "safe_level", 
                "mean_median", 'strategy_name', 'is_live', "asset_class", "asset_type", "exec_type"]

    elif args.type == "pair_breakout":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'rsi_sigma', 'atr_min', 'atr_max', 'market', "bb_lookback", 'rsi_lookback', 'bb_rsi_lim', \
                "rsi_period", "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period",
                'sl_atr_period', 'bb_sl', "rsi_sl", "long_short", "bb_kc", "kc_atr_param", "kc_atr_min", "kc_atr_max", "rsi_vol_min", "rsi_vol_max", "pb_multiplier", "alert_level", "safe_level", 
                "mean_median", 'strategy_name', 'is_live', "asset_class", "asset_type", "exec_type"]
    
        #
        """
        parent_stratid	Coin1	Coin2	PB	SL	bband/kc_sigma	agg_time	rsi_sigma	ATR_min	ATR_max	market	bb_lookback	rsi_lookback	bb_rsi_lim	rsi_period	market_signal_length_min
        market_signal_length_max	adaptive_atr_period	sl_atr_period	bb_sl	rsi_sl	long_short	kc_atr_param	kc_atr_min	kc_atr_max	rsi_vol_min	rsi_vol_max	pb_multiplier	alert_level	safe_level
        BB_KC	Strategy_name	Asset_type	mean_median	IsLive	exec_type	asset_class
        """

    elif args.type == "sa_reversal":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback1", "bb_lookback2", "bb_timeperiod_list_constant", "fast_slow", 'bb_lim', \
                 "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period", 'sl_atr_period', "atr_mult_second_entry_perc", "atr_sl_mult", \
                "rsi_sl", "long_short", "kc_atr_param", "kc_atr_min", "kc_atr_max", "pb_multiplier", "threshold", "bb_kc", 'strategy_name', 'is_live', "asset_class", \
                "asset_type", "exec_type"]

    elif args.type == "pair_reversal":
        RENAME_COL_DICT = {"bband/kc_sigma": "std",  "islive": "is_live"}
        INT_COL_LS = ['parent_stratid', 'is_live', 'adaptive_atr_period']
        COL_LS = ['parent_stratid', 'coin1', 'coin2', 'pb', 'sl', 'std', 'agg_time', 'atr_min', 'atr_max', 'market', "bb_lookback1", "bb_lookback2", "bb_timeperiod_list_constant", "fast_slow", 'bb_lim', \
                 "market_signal_length_min", "market_signal_length_max", "adaptive_atr_period", 'sl_atr_period', "atr_mult_second_entry_perc", "atr_sl_mult", \
                "rsi_sl", "long_short", "kc_atr_param", "kc_atr_min", "kc_atr_max", "pb_multiplier", "threshold", "bb_kc", 'strategy_name', 'is_live', "asset_class", \
                "asset_type", "exec_type"]
        
    else:
        raise ValueError("Invalid type")

##
df = pd.read_csv(args.file, index_col=0)
df = df.rename(columns={x: x.lower() for x in df.columns})
df = df.rename(columns=RENAME_COL_DICT)
assert set(df.columns.tolist()) == set(COL_LS), "Columns are not the same"
## Running eval on dtype == object columns
for col in df.columns:
    if df[col].dtype == object:
        if col in ['coin', 'coin1', 'coin2', 'agg_time', 'long_short', 'bb_kc', 'strategy_name', 'market', "ma_type", "target", "exchange_list", "asset_type", "asset_class", "fast_slow", "mean_median", "band_constr", "calibration_end"]:
            df[col] = df[col].astype(str)
        
        else:    
            df[col] = df[col].apply(eval)

## 
for col in INT_COL_LS:
    print("CONVERTING TO INT", col)
    df[col] = df[col].astype(int)

##
df['strategy_name'] = df['strategy_name'].apply(lambda x: x.lower())

##
df = df.replace({np.nan: None})

# ALL THE ROWS IN DB
cur.execute("SELECT * FROM submodel_parameters")
results = cur.fetchall()

PREV_STRAT_PARAMS = {x:y for x,y in results}

##
for tup in tqdm(df.itertuples()):
    common_checks(tup, args.asset_class)
    if args.asset_class == "som":
        if args.type == "breakout":
            all_checks_breakout_som(tup)
            DUMP_DICT = get_dump_dict_breakout_som(tup, pair=False)

        elif args.type == "momentum":
            all_checks_momentum_som(tup)
            DUMP_DICT = get_dump_dict_momentum_som(tup)
        
        elif args.type == 'pair_reversal_vol_target':
            all_checks_reversal_vol_target_som(tup, pair=True)
            DUMP_DICT = get_dump_dict_pairs_reversal_vol_target_som(tup, pair=True)
        
        elif args.type == "pair_breakout":
            all_checks_breakout_som(tup, pair=True)
            DUMP_DICT = get_dump_dict_breakout_som(tup, pair=True)
        
        elif args.type == "pair_breakout_median":
            all_checks_breakout_median_som(tup, pair=True)
            DUMP_DICT = get_dump_dict_breakout_som_median(tup, pair=True)
        
        elif args.type == "pair_reversal2":
            all_checks_reversal2_som(tup, pair=True)
            DUMP_DICT = get_dump_dict_pairs_reversal2_som(tup, pair=True)

        elif args.type == "directional_momentum":
            all_checks_directional_momentum_som(tup)
            DUMP_DICT = get_dump_dict_directional_momentum_som(tup)

        elif args.type == "pair_relative_value":
            all_checks_pair_relative_value_som(tup)
            DUMP_DICT = get_dump_dict_pairs_relative_value_som(tup)

        elif args.type == "pair_momentum":
            all_checks_pair_momentum_som(tup)
            DUMP_DICT = get_dump_dict_pairs_momentum_som(tup)

        elif args.type == "pair_lead_lag":
            all_checks_pair_lead_lag_som(tup)
            DUMP_DICT = get_dump_dict_pairs_lead_lag_som(tup)

        else:
            raise ValueError("Invalid type")

    elif args.asset_class == "mangal":
        if args.type == "sa_breakout":
            all_checks_breakout_mangal(tup)
            DUMP_DICT = get_dump_dict_breakout_mangal(tup, pair=False)
        
        elif args.type == "pair_breakout":
            all_checks_breakout_mangal_pairs(tup)
            DUMP_DICT = get_dump_dict_breakout_mangal(tup, pair=True)
        
        elif args.type == "sa_reversal":
            all_checks_reversal_mangal(tup)
            DUMP_DICT = get_dump_dict_reversal_mangal(tup)
        
        elif args.type == "pair_reversal":
            all_checks_reversal_mangal(tup, pair=True)
            DUMP_DICT = get_dump_dict_reversal_mangal(tup, pair=True)

        else:
            raise ValueError("Invalid type")    
    
    else:
        raise ValueError("Invalid type")
    
    ##
    assert len(DUMP_DICT) == len(df.columns.tolist()), "Length of the dictionary is not the same as the columns in the dataframe"

    if tup.parent_stratid in PREV_STRAT_PARAMS:
        if PREV_STRAT_PARAMS[tup.parent_stratid] == DUMP_DICT:
            print("NO CHANGE IN PARAMETERS FOR THE STRATEGY ID", tup.parent_stratid)
            continue
        
        else:
            diff_dict_keys = {k: DUMP_DICT[k] for k in set(DUMP_DICT) - set(PREV_STRAT_PARAMS[tup.parent_stratid])}
            if diff_dict_keys:
                print("KEYS CHANGED FOR THE STRATEGY ID", tup.parent_stratid, diff_dict_keys)

            ##
            diff_dict_value = {}
            for k in set(DUMP_DICT) & set(PREV_STRAT_PARAMS[tup.parent_stratid]):
                if DUMP_DICT[k] != PREV_STRAT_PARAMS[tup.parent_stratid][k]:
                    diff_dict_value[k] = DUMP_DICT[k]

            if diff_dict_value:
                print("VALUES CHANGED FOR THE STRATEGY ID", tup.parent_stratid, diff_dict_value)
            
            # import ipdb; ipdb.set_trace()
    
    
    ## insert the dictionary into the PostgreSQL table
    insert_query = """
        INSERT INTO submodel_parameters (parent_trading_model, model_parameters) VALUES (%s, %s)
        ON CONFLICT (parent_trading_model) DO UPDATE SET model_parameters = excluded.model_parameters;
        """

    cur.execute(insert_query, (tup.parent_stratid, json.dumps(DUMP_DICT)))

##
conn.commit()
cur.close()
conn.close()
