

import math

## shared_codes renamed get_current_branch -> get_current_branch_env at the submodule bump
from shared_codes.utils.config_utils import get_current_branch_env as get_current_branch

## New-sleeve parent_stratid bands. Each sleeve owns a full band; global ids are packed
## cumulatively from the band start in the frozen params.json universe order by
## create_signalGEN_params_csv.py. Universe composition, TFs and cells-per-asset are
## deliberately NOT pinned here — they live in each bundle and can differ per asset/pair;
## the checks below enforce only band membership, the house id strides (pair strategies
## with 2 entries reserve 4 ids per cell, single-entry pair strategies reserve 2 — the
## +1 slots are the leg-2 ids used downstream), and the sleeves' structural laws. The
## id <-> asset mapping itself is owned by the generator + the manually approved CSV.
NEW_SLEEVE_BAND_WIDTH = 10000000
DM_SOM_BAND_START = 10000001
PRV_SOM_BAND_START = 30000001
PRV_SOM_TF_STRIDE = 4               # 2 entries x 2 legs; tranche-2 DB streams post at +2
PM_SOM_BAND_START = 40000001
PM_SOM_TF_STRIDE = 2                # single entry x 2 legs
PLL_SOM_BAND_START = 50000001
PLL_SOM_TF_STRIDE = 2               # single entry x 2 legs
DM_SOM_M_LONG, DM_SOM_M_SHORT = 4.0, 1.5   # dde_mult = M_side * DDE_base (loader-asserted law)

def coin_check(coin, asset_class):
    
    if asset_class == 'som':
        assert coin in ["BTC-USDT.PERP", "ETH-USDT.PERP", "BNB-USDT.PERP", "SOL-USDT.PERP", "LINK-USDT.PERP", "MATIC-USDT.PERP", "AAVE-USDT.PERP",
        "XRP-USDT.PERP", "DOGE-USDT.PERP", "AVAX-USDT.PERP", "ADA-USDT.PERP", "DOT-USDT.PERP", "UNI-USDT.PERP"], f"COIN is not in the list: {coin}"

    elif asset_class == 'mangal':
        pass
    
    else:
        raise ValueError("Invalid target")
    

def check_exchange(tup, asset_class):
    if asset_class == "som":
        if get_current_branch() == 'dev':
            exchange_ls = tup.exchange_list.split(';')
            for exchn in exchange_ls:
                assert exchn in ['sim_okex', 'sim_binancefutures'], "EXCHANGE_LIST is not in the list"

        elif get_current_branch() == 'main':
            exchange_ls = tup.exchange_list.split(';')
            for exchn in exchange_ls:
                assert exchn in ['okex', 'binancefutures'], "EXCHANGE_LIST is not in the list"
    
    elif asset_class == "mangal":
        raise NotImplementedError("Not implemented yet")

    else:
        raise ValueError("Invalid branch")
    

def common_checks(tup, asset_class):
    
    # check_exchange(tup, tup.asset_class)
    ## COIN CHECK
    if tup.asset_class == "som":
        if tup.strategy_name == "pairs_momentum":
            pass

        else:
            if hasattr(tup, 'coin'):
                coin_check(tup.coin, tup.asset_class)
            else:
                coin_check(tup.coin1, tup.asset_class)
                coin_check(tup.coin2, tup.asset_class)
    
    ##
    assert tup.asset_class == asset_class, "ASSET_CLASS not matching"
    assert tup.asset_class in ['som', 'mangal'], "TARGET is not in the list"
    assert tup.exec_type in [1,2,3,4,6,7], "EXEC_TYPE is not in the list"
    assert tup.parent_stratid > 0, "PARENT_STRATID is not > 0"

def all_checks_breakout_mangal_pairs(tup):
    
    ###
    if tup.pb is not None:
        assert tup.pb >= 0, "PB is not >= 0"
    
    ## SL CHECKS
    assert tup.sl >= 0, "SL is not >= 0"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    ## STD CHECKS
    assert tup.std >= 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## rsi period
    assert tup.rsi_period is not None, "RSI_PERIOD is None"

    ## RSI
    assert tup.rsi_sigma >= 0, "RSI is not >= 0"
    
    ## ATR_MIN, ATR_MAX
    assert tup.atr_min >= 0, "ATR_MIN is not >= 0"
    assert tup.atr_max >= 0, "ATR_MAX is not >= 0"
    assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"
    
    ## market
    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ## bb/rsi lookback
    assert 10 >= tup.bb_lookback >= 0, "BB_LOOKBACK is not in the list"
    assert 10 >= tup.rsi_lookback >= 0, "RSI_LOOKBACK is not in the list"

    ##
    assert tup.bb_rsi_lim > 0, "BB_RSI_LIM is not > 0"
    assert tup.rsi_period == 14, "RSI_PERIOD is not 14"

    ##
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"
    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period == 14, "ADAPTIVE_ATR_PERIOD is not >= 0"
    assert tup.sl_atr_period == 14, "SL_ATR_PERIOD is not >= 0"

    ## KC ATR CHECKS
    assert tup.kc_atr_param in [1,2], "KC_ATR_PARAM is not in the list"

    assert isinstance(tup.kc_atr_min, list), "KC_ATR_MIN is not a list"
    assert isinstance(tup.kc_atr_max, list), "KC_ATR_MAX is not a list"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), "KC_ATR_MIN and KC_ATR_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), "KC_ATR_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    ## RSI VOL CHECKS
    assert isinstance(tup.rsi_vol_min, list), "RSI_VOL_MIN is not a list"
    assert isinstance(tup.rsi_vol_max, list), "RSI_VOL_MAX is not a list"
    assert len(tup.rsi_vol_min) == len(tup.rsi_vol_max), "RSI_VOL_MIN and RSI_VOL_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.rsi_vol_min), "RSI_VOL_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.rsi_vol_max), "RSI_VOL_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.rsi_vol_min), "RSI_VOL_MIN is not > 0"
    assert all(x >= 0 for x in tup.rsi_vol_max), "RSI_VOL_MAX is not > 0"

    assert tup.pb_multiplier > 0, "PB_MULTIPLIER is not > 0"
    assert tup.alert_level != 0, "ALERT_LEVEL is not > 0"
    assert tup.safe_level != 0, "SAFE_LEVEL is not > 0"

    ##
    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc'], "BB_KC is not in the list"
    assert tup.strategy_name in ['breakout1', 'breakout2'], "STRATEGY_NAME not in the list"
    assert tup.is_live in [0, 1], "IS_LIVE is not in the list"
    assert tup.mean_median in ["mean", "median"], "MEAN_MEDIAN is not in the list"

    nan_check = [tup.bb_sl, tup.rsi_sl]
    
    ## assert all nan check are none
    all_none = all(attr is None for attr in nan_check)
    assert all_none, "VALUES NOT NONE"

    assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
    assert tup.exec_type == 4, "EXEC_TYPE should by 4"


def all_checks_breakout_mangal(tup, pair=False):
    
    ## PB CHECKS
    if tup.pb is not None:
        assert tup.pb >= 0, "PB is not >= 0"
    
    ## SL CHECKS
    assert tup.sl >= 0, "SL is not >= 0"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    ## STD CHECKS
    assert tup.std >= 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## RSI
    assert tup.rsi_sigma >= 0, "RSI is not >= 0"
    
    ## ATR_MIN, ATR_MAX
    assert tup.atr_min >= 0, "ATR_MIN is not >= 0"
    assert tup.atr_max >= 0, "ATR_MAX is not >= 0"
    assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"
    
    ## market
    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ##
    assert tup.bb_lim > 0, "BB_LIM is not > 0"
    assert tup.rsi_lim, "RSI_LIM is not > 0"

    ##
    # partially_adaptive_attr = [tup.bb_lookback, tup.rsi_lookback, tup.rsi_period]
    # # partially_adaptive_attr = [tup.bb_lookback, tup.rsi_lookback, tup.rsi_period, tup.market_ma1, tup.market_ma2]

    # if tup.bb_lookback is None:
    #     assert all(attr is None for attr in partially_adaptive_attr), "VALUES NOT NONE"

    # else:
    #     assert all(attr >= 0 for attr in partially_adaptive_attr), "VALUES NOT CORRECT"
        # assert tup.bb_lookback >= 0, "BB_LOOKBACK is not >= 0"
        # assert tup.rsi_lookback >= 0, "RSI_LOOKBACK is not >= 0"
    
    ## SINCE NO FRAME, ALL NONE
    #  "frama_fast_fast_ma", "frama_fast_slow_ma", "frama_fast_malength", "frama_slow_fast_ma", "frama_slow_slow_ma", "frama_slow_malength"
    frama_attr = [tup.frama_fast_fast_ma, tup.frama_fast_slow_ma, tup.frama_fast_malength, tup.frama_slow_fast_ma, 
                  tup.frama_slow_slow_ma, tup.frama_slow_malength]
    ##
    assert all(attr is None for attr in frama_attr), "VALUES NOT NONE"

    ##
    # bb_length_min	bb_length_max	rsi_length_min	rsi_length_max	market_signal_length_min	market_signal_length_max	rsi_period_min	rsi_period_max
    fully_adaptive_attr = [tup.bb_length_min, tup.bb_length_max, tup.rsi_length_min, tup.rsi_length_max,
                            tup.market_signal_length_min, tup.market_signal_length_max, tup.rsi_period_min, tup.rsi_period_max]

    # if tup.bb_length_min is None:
    #     assert all(attr is None for attr in fully_adaptive_attr), "VALUES NOT NONE"
    
    # else:
    #     assert all(attr > 0 for attr in fully_adaptive_attr), "VALUES NOT CORRECT"
        # assert tup.bb_length_min >= 0, "BB_LENGTH_MIN is not >= 0"
        # assert tup.bb_length_max >= 0, "BB_LENGTH_MAX is not >= 0"
        # assert tup.rsi_length_min >= 0, "RSI_LENGTH_MIN is not >= 0"
        # assert tup.rsi_length_max >= 0, "RSI_LENGTH_MAX is not >= 0"
        # assert tup.market_signal_length_min >= 0, "MARKET_SIGNAL_LENGTH_MIN is not >= 0"
        # assert tup.market_signal_length_max >= 0, "MARKET_SIGNAL_LENGTH_MAX is not >= 0"
        # assert tup.rsi_period_min >= 0, "RSI_PERIOD_MIN is not >= 0"
        # assert tup.rsi_period_max >= 0, "RSI_PERIOD_MAX is not >= 0"
    
    if tup.tradj_malength is not None:
        assert tup.tradj_malength > 0, "TRADJ_MA_LENGTH is not >= 0"
    
    if tup.trailing_sl is not None:
        assert tup.trailing_sl > 0, "TRAILING_SL is not >= 0"

    assert tup.rsi_period is not None, "RSI_PERIOD is None"
    
    ##
    assert tup.adaptive_atr_period > 0, "ADAPTIVE_ATR_PERIOD is not >= 0"
    assert tup.sl_atr_period > 0, "SL_ATR_PERIOD is not >= 0"

    assert tup.bb_sl is None, "BB_SL is not None"
    assert tup.rsi_sl is not None, "RSI_SL is not None"
    if tup.dx is not None:
        assert tup.dx > 0, "DX is not >= 0"
        assert tup.dy > 0, "DY is not >= 0"
    else:
        assert tup.dx is None, "DX is not None"
        assert tup.dy is None, "DY is not None"

    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc'], "BB_KC is not in the list"
    assert tup.strategy_name in ['breakout', 'reversal'], "STRATEGY_NAME not in the list"
    assert tup.is_live in [0, 1], "IS_LIVE is not in the list"

    assert tup.exec_type == 3, "EXEC_TYPE should by 3"
    assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"


def all_checks_reversal_mangal(tup, pair=False):

    ## SL CHECKS
    assert tup.sl > 0, "SL is not >= 0"
    if tup.pb is not None:
        assert tup.pb > 0, "PB is not >= 0"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    assert tup.parent_stratid % 2 == 1, "STRATEGY_ID is not odd"

    ## STD CHECKS
    assert tup.std > 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## atr min/max
    assert tup.atr_min is None, "ATR_MIN is not >= 0"
    assert tup.atr_max is None, "ATR_MAX is not >= 0"

    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ##
    assert tup.bb_lim > 0, "BB_LIM is not > 0"

    ##
    assert tup.fast_slow in ["fast", "slow"], "FAST_SLOW is not in the list"
    
    if tup.strategy_name == 'reversal1':
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_lookback2 is None, "BB_LOOKBACK is not >= 0"
        if tup.fast_slow == "slow":
            assert tup.bb_timeperiod_list_constant is not None, "BB_TIMEPERIOD_LIST_CONSTANT is not None"
    
    elif tup.strategy_name == 'reversal2':
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"            
        assert tup.bb_lookback2 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_timeperiod_list_constant is None, "BB_TIMEPERIOD_LIST_CONSTANT is not None"
    
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"

    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period > 0, "ADAPTIVE_ATR_PERIOD is not >= 0"

    ##
    assert tup.sl_atr_period > 0, "SL_ATR_PERIOD is not >= 0"
    assert tup.atr_sl_mult > 0, "ATR_SL_MULT is not >= 0"

    ##
    assert tup.atr_mult_second_entry_perc > 0, "ATR_MULT_SECOND_ENTRY is not >= 0"

    ##
    assert tup.rsi_sl is None, "RSI_SL is not None"

    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc'], "BB_KC is not in the list"
    assert tup.strategy_name in ['reversal1', "reversal2"], "STRATEGY_NAME not in the list"

    ##
    assert tup.kc_atr_param in [1,2], "KC_ATR_PARAM is not in the list"
    assert isinstance(tup.kc_atr_min, list), "KC_ATR_MIN is not a list"
    assert isinstance(tup.kc_atr_max, list), "KC_ATR_MAX is not a list"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), "KC_ATR_MIN and KC_ATR_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), "KC_ATR_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    assert len(tup.kc_atr_min) > 0 and len(tup.kc_atr_max) > 0, "KC_ATR_MIN and KC_ATR_MAX are empty lists"

    for kc_atr_min_tmp, kc_atr_max_tmp in zip(tup.kc_atr_min, tup.kc_atr_max):
        assert kc_atr_max_tmp > kc_atr_min_tmp, "KC_ATR_MAX is not > KC_ATR_MIN"

    assert tup.pb_multiplier > 0, "PB_MULTIPLE is not > 0"
    assert (tup.threshold == 0), "THRESHOLD is not 0"

    if pair:
        assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 4, "EXEC_TYPE should by 4"
    else:
        assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 3, "EXEC_TYPE should by 3"



def get_dump_dict_reversal_mangal(tup, pair=False):
    ##
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin

    DUMP_DICT['pft_take'] = tup.pb
    DUMP_DICT['stop_loss'] = tup.sl

    DUMP_DICT['std'] = tup.std
    DUMP_DICT['agg_time'] = tup.agg_time

    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max

    DUMP_DICT['market'] = tup.market
    DUMP_DICT['bb_lookback1'] = tup.bb_lookback1
    DUMP_DICT['bb_lookback2'] = tup.bb_lookback2
    DUMP_DICT["bb_timeperiod_list_constant"] = tup.bb_timeperiod_list_constant
    DUMP_DICT["fast_slow"] = tup.fast_slow
    DUMP_DICT['bb_lim'] = tup.bb_lim

    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    DUMP_DICT["adaptive_atr_period"] = tup.adaptive_atr_period

    ##
    DUMP_DICT['sl_atr_period'] = tup.sl_atr_period

    DUMP_DICT['atr_mult_second_entry_perc'] = tup.atr_mult_second_entry_perc

    DUMP_DICT['atr_sl_mult'] = tup.atr_sl_mult

    DUMP_DICT['rsi_sl'] = tup.rsi_sl

    ##
    DUMP_DICT['kc_atr_param'] = tup.kc_atr_param
    DUMP_DICT['kc_atr_min'] = tup.kc_atr_min
    DUMP_DICT['kc_atr_max'] = tup.kc_atr_max
    DUMP_DICT['pb_multiplier'] = tup.pb_multiplier

    DUMP_DICT["threshold"] = tup.threshold
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ##
    DUMP_DICT['bb_kc'] = tup.bb_kc
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()

    return DUMP_DICT


def get_dump_dict_breakout_mangal(tup, pair=False):
    
    ##
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['mean_median'] = tup.mean_median
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin
    
    DUMP_DICT['pft_take'] = tup.pb
    
    ##
    DUMP_DICT['stop_loss'] = tup.sl
    DUMP_DICT['std'] = tup.std

    DUMP_DICT['bb_kc'] = tup.bb_kc
    
    ## ma
    DUMP_DICT['agg_time'] = tup.agg_time
    
    ##
    DUMP_DICT['rsi_sigma'] = tup.rsi_sigma
    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max
    DUMP_DICT['market'] = tup.market
    DUMP_DICT['bb_lookback'] = tup.bb_lookback
    DUMP_DICT['rsi_lookback'] = tup.rsi_lookback
    DUMP_DICT['bb_rsi_lim'] = tup.bb_rsi_lim
    DUMP_DICT["rsi_period"] = tup.rsi_period

    ##
    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    ##
    DUMP_DICT["adaptive_atr_period"] = tup.adaptive_atr_period
    DUMP_DICT["sl_atr_period"] = tup.sl_atr_period

    ##
    DUMP_DICT['bb_sl'] = tup.bb_sl
    DUMP_DICT["rsi_sl"] = tup.rsi_sl

    ##
    DUMP_DICT['kc_atr_param'] = tup.kc_atr_param
    DUMP_DICT['kc_atr_min'] = tup.kc_atr_min
    DUMP_DICT['kc_atr_max'] = tup.kc_atr_max
    DUMP_DICT['rsi_vol_min'] = tup.rsi_vol_min
    DUMP_DICT['rsi_vol_max'] = tup.rsi_vol_max
    DUMP_DICT['pb_multiplier'] = tup.pb_multiplier
    DUMP_DICT['alert_level'] = tup.alert_level
    DUMP_DICT['safe_level'] = tup.safe_level

    ##
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


def all_checks_breakout_som(tup, pair=False):
    ###
    if tup.pb is not None:
        assert tup.pb >= 0, "PB is not >= 0"
    
    ## SL CHECKS
    assert tup.sl >= 0, f"SL is not >= 0: {tup.sl}"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    ## STD CHECKS
    assert tup.std >= 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## ATR_MIN, ATR_MAX
    assert tup.atr_min is None, "ATR_MIN is not None"
    assert tup.atr_max is None, "ATR_MAX is not None"
    # assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"
    
    ## market
    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ## bb/rsi lookback
    assert tup.bb_lookback > 0, f"BB_LOOKBACK is not in the range: {tup.bb_lookback}"

    ##
    assert tup.bb_lim >= 0, f"BB_LIM is not > 0: {tup.bb_lim}"

    ##
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"
    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period == 14, "ADAPTIVE_ATR_PERIOD is not >= 0"
    assert tup.sl_atr_period == 14, "SL_ATR_PERIOD is not >= 0"

    ## KC ATR CHECKS
    assert tup.kc_atr_param in [1,2], "KC_ATR_PARAM is not in the list"

    assert isinstance(tup.kc_atr_min, list), "KC_ATR_MIN is not a list"
    assert isinstance(tup.kc_atr_max, list), "KC_ATR_MAX is not a list"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), "KC_ATR_MIN and KC_ATR_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), "KC_ATR_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    ##
    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc'], "BB_KC is not in the list"
    assert tup.strategy_name in ['breakout1', 'breakout2'], "STRATEGY_NAME not in the list"
    assert tup.is_live in [0, 1], "IS_LIVE is not in the list"
    assert tup.mean_median in ["mean", "median"], "MEAN_MEDIAN is not in the list"

    if pair:
        assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 2, "EXEC_TYPE should by 2"
    else:
        assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 1, "EXEC_TYPE should by 1"


def get_dump_dict_breakout_som(tup, pair=False):
    
    ##
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['mean_median'] = tup.mean_median
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin
    
    DUMP_DICT['pft_take'] = tup.pb
    
    ##
    DUMP_DICT['stop_loss'] = tup.sl
    DUMP_DICT['std'] = tup.std

    DUMP_DICT['bb_kc'] = tup.bb_kc
    
    ##
    DUMP_DICT['agg_time'] = tup.agg_time

    ##
    DUMP_DICT["kc_atr_param"] = tup.kc_atr_param
    DUMP_DICT["kc_atr_min"] = tup.kc_atr_min
    DUMP_DICT["kc_atr_max"] = tup.kc_atr_max

    ##
    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max
    DUMP_DICT['market'] = tup.market
    DUMP_DICT['bb_lookback'] = tup.bb_lookback
    DUMP_DICT['bb_lim'] = tup.bb_lim

    ##
    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    ##
    DUMP_DICT["adaptive_atr_period"] = tup.adaptive_atr_period
    DUMP_DICT["sl_atr_period"] = tup.sl_atr_period

    ##
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


##
def all_checks_breakout_median_som(tup, pair=True):

    ###
    if tup.pb is not None:
        assert tup.pb >= 0, "PB is not >= 0"
    
    ## SL CHECKS
    assert tup.sl >= 0, f"SL is not >= 0: {tup.sl}"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    ## STD CHECKS
    assert tup.std >= 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## ATR_MIN, ATR_MAX
    assert tup.atr_min >= 0, "ATR_MIN is not >= 0"
    assert tup.atr_max >= 0, "ATR_MAX is not >= 0"
    assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"
    
    ## market
    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ## bb/rsi lookback
    assert 15 >= tup.bb_lookback > 0, "BB_LOOKBACK is not in the list"

    ##
    assert tup.bb_lim >= 0, f"BB_LIM is not > 0: {tup.bb_lim}"

    ##
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"
    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period == 14, "ADAPTIVE_ATR_PERIOD is not >= 0"

    ##
    assert tup.sl_atr_period == 14, "SL_ATR_PERIOD is not >= 0"

    ## KC ATR CHECKS
    assert tup.kc_atr_param in [1,2], "KC_ATR_PARAM is not in the list"

    assert isinstance(tup.kc_atr_min, list), "KC_ATR_MIN is not a list"
    assert isinstance(tup.kc_atr_max, list), "KC_ATR_MAX is not a list"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), "KC_ATR_MIN and KC_ATR_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), "KC_ATR_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    ##
    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc'], "BB_KC is not in the list"
    assert tup.strategy_name in ['breakout3', 'breakout4'], "STRATEGY_NAME not in the list"
    assert tup.is_live in [0, 1], "IS_LIVE is not in the list"
    assert tup.mean_median in ["median"], "MEAN_MEDIAN is not in the list"

    if pair:
        assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
        assert tup.exec_type in [2, 6], "EXEC_TYPE should by 2"
    else:
        assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 1, "EXEC_TYPE should by 1"

##
def get_dump_dict_breakout_som_median(tup, pair=False):
    
    ##
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['mean_median'] = tup.mean_median
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin
    
    DUMP_DICT['pft_take'] = tup.pb

    ##
    DUMP_DICT['stop_loss'] = tup.sl
    DUMP_DICT['std'] = tup.std

    DUMP_DICT['bb_kc'] = tup.bb_kc
    
    ## ma
    DUMP_DICT['agg_time'] = tup.agg_time
    
    ##
    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max
    DUMP_DICT['market'] = tup.market
    DUMP_DICT['bb_lookback'] = tup.bb_lookback
    DUMP_DICT['bb_lim'] = tup.bb_lim
    DUMP_DICT['adaptive_atr_period'] = tup.adaptive_atr_period

    ##
    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    ##
    DUMP_DICT["sl_atr_period"] = tup.sl_atr_period

    ##
    DUMP_DICT['kc_atr_param'] = tup.kc_atr_param
    DUMP_DICT['kc_atr_min'] = tup.kc_atr_min
    DUMP_DICT['kc_atr_max'] = tup.kc_atr_max

    ##
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


##
def all_checks_reversal_vol_target_som(tup, pair=False):

    ##
    assert pair is True, "PAIR is not True"

    ## SL CHECKS
    assert tup.sl > 0, "SL is not >= 0"
    if tup.pb is not None:
        assert tup.pb > 0, "PB is not >= 0"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    assert tup.parent_stratid % 2 == 1, "STRATEGY_ID is not odd"

    ## STD CHECKS
    assert tup.std > 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## atr min/max
    assert tup.atr_min is None, "ATR_MIN is not None"
    assert tup.atr_max is None, "ATR_MAX is not None"
    # assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"

    ## mean_median
    assert tup.mean_median in ["mean", "median"], "MEAN_MEDIAN is not in the list"

    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ##
    assert tup.bb_lim > 0, "BB_LIM is not > 0"
    
    if tup.strategy_name in ['reversal1', 'qreversal1']:
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_lookback2 >= 0, "BB_LOOKBACK is not >= 0"
    
    elif tup.strategy_name in ['reversal2', 'qreversal2']:
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_lookback2 >= 0, "BB_LOOKBACK is not >= 0"
    
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"

    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period > 0, "ADAPTIVE_ATR_PERIOD is not >= 0"

    ##
    assert tup.sl_atr_period > 0, "SL_ATR_PERIOD is not >= 0"
    assert tup.atr_sl_mult > 0, "ATR_SL_MULT is not >= 0"

    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc', 'kama'], "BB_KC is not in the list"
    assert tup.strategy_name in ['reversal1', "reversal2", "qreversal1", "qreversal2"], "STRATEGY_NAME not in the list"

    ##
    assert tup.local_stop_cap > 0, f"LOCAL_STOP_CAP is not > 0: {tup.local_stop_cap}"
    assert 15 > tup.local_stop_cap_multiplier > 0, f"LOCAL_STOP_CAP_MULTIPLIER is not > 0: {tup.local_stop_cap_multiplier}"
    assert 60 > tup.global_cap > 0, f"GLOBAL_CAP is not > 0: {tup.global_cap}"

    assert 120 >= tup.halflife_param > 30, f"HALFLIFE_PARAM is not >= 0: {tup.halflife_param}"
    assert tup.lower_unifiedvar_level >= 0, f"LOWER_UNIFIEDVAR_LEVEL is not >= 0: {tup.lower_unifiedvar_level}"
    assert 0.01 > tup.upper_unifiedvar_level > 0, "UPPER_UNIFIEDVAR_LEVEL is not > 0"
    assert 5e-4 > tup.vol_target > 1e-4, f"VOL_TARGET is not > 0: {tup.vol_target}"

    assert isinstance(tup.tradeable_candle_list, list), f"TRADEABLE_CANDLE_LIST is not a list: {tup.tradeable_candle_list}"
    assert all(isinstance(x, int) for x in tup.tradeable_candle_list), f"TRADEABLE_CANDLE_LIST is not a list of integers: {tup.tradeable_candle_list}"
    assert all(x >= 0 for x in tup.tradeable_candle_list), f"TRADEABLE_CANDLE_LIST is not a list of non-negative integers: {tup.tradeable_candle_list}"
    assert len(tup.tradeable_candle_list) > 0, f"TRADEABLE_CANDLE_LIST is an empty list: {tup.tradeable_candle_list}"

    ##
    assert tup.kc_atr_param in [1,2], f"KC_ATR_PARAM is not in the list: {tup.kc_atr_param}"
    assert isinstance(tup.kc_atr_min, list), f"KC_ATR_MIN is not a list: {tup.kc_atr_min}"
    assert isinstance(tup.kc_atr_max, list), f"KC_ATR_MAX is not a list: {tup.kc_atr_max}"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), f"KC_ATR_MIN and KC_ATR_MAX are not of the same length: {len(tup.kc_atr_min)} != {len(tup.kc_atr_max)}"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), f"KC_ATR_MAX is not a list of numbers: {tup.kc_atr_max}"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    assert len(tup.kc_atr_min) > 0 and len(tup.kc_atr_max) > 0, "KC_ATR_MIN and KC_ATR_MAX are empty lists"

    for kc_atr_min_tmp, kc_atr_max_tmp in zip(tup.kc_atr_min, tup.kc_atr_max):
        assert kc_atr_max_tmp >= kc_atr_min_tmp, "KC_ATR_MAX is not > KC_ATR_MIN"

    if pair:
        assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 7, "EXEC_TYPE should by 7"
    else:
        assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 1, "EXEC_TYPE should by 1"


##
def all_checks_reversal2_som(tup, pair=False):
    
    ##
    assert pair is True, "PAIR is not True"

    ## SL CHECKS
    assert tup.sl > 0, "SL is not >= 0"
    if tup.pb is not None:
        assert tup.pb > 0, "PB is not >= 0"
    
    ## STRATEGY_ID
    assert tup.parent_stratid > 0, "STRATEGY_ID is not >= 0"
    
    assert tup.parent_stratid % 2 == 1, "STRATEGY_ID is not odd"

    ## STD CHECKS
    assert tup.std > 0, "STD is not >= 0"
    
    ## AGG_TIME
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    
    ## atr min/max
    assert tup.atr_min is None, "ATR_MIN is not None"
    assert tup.atr_max is None, "ATR_MAX is not None"
    # assert tup.atr_min < tup.atr_max, "ATR_MIN is not < ATR_MAX"

    ## mean_median
    assert tup.mean_median in ["mean", "median"], "MEAN_MEDIAN is not in the list"

    assert tup.market in ['longmarket', 'shortmarket'], "MARKET is not in the list"

    ##
    assert tup.bb_lim > 0, "BB_LIM is not > 0"
    
    if tup.strategy_name in ['reversal1', 'qreversal1']:
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_lookback2 >= 0, "BB_LOOKBACK is not >= 0"
    
    elif tup.strategy_name in ['reversal2', 'qreversal2']:
        assert tup.bb_lookback1 >= 0, "BB_LOOKBACK is not >= 0"
        assert tup.bb_lookback2 >= 0, "BB_LOOKBACK is not >= 0"
    
    assert tup.market_signal_length_min > 0, "MARKET_SIGNAL_LENGTH_MIN is not > 0"
    assert tup.market_signal_length_max > 0, "MARKET_SIGNAL_LENGTH_MAX is not > 0"

    assert tup.market_signal_length_min <= tup.market_signal_length_max, "MARKET_SIGNAL_LENGTH_MIN is not <= MARKET_SIGNAL_LENGTH_MAX"

    ##
    assert tup.adaptive_atr_period > 0, "ADAPTIVE_ATR_PERIOD is not >= 0"

    ##
    assert tup.sl_atr_period > 0, "SL_ATR_PERIOD is not >= 0"
    assert tup.atr_sl_mult > 0, "ATR_SL_MULT is not >= 0"

    assert tup.long_short in ['long', 'short'], "LONG_SHORT is not in the list"
    assert tup.bb_kc in ['bb', 'kc', 'kama'], "BB_KC is not in the list"
    assert tup.strategy_name in ['reversal1', "reversal2", "qreversal1", "qreversal2"], "STRATEGY_NAME not in the list"

    ##
    assert tup.kc_atr_param in [1,2], "KC_ATR_PARAM is not in the list"
    assert isinstance(tup.kc_atr_min, list), "KC_ATR_MIN is not a list"
    assert isinstance(tup.kc_atr_max, list), "KC_ATR_MAX is not a list"
    assert len(tup.kc_atr_min) == len(tup.kc_atr_max), "KC_ATR_MIN and KC_ATR_MAX are not of the same length"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_min), "KC_ATR_MIN is not a list of numbers"
    assert all(isinstance(x, (int, float)) for x in tup.kc_atr_max), "KC_ATR_MAX is not a list of numbers"

    assert all(x >= 0 for x in tup.kc_atr_min), "KC_ATR_MIN is not > 0"
    assert all(x >= 0 for x in tup.kc_atr_max), "KC_ATR_MAX is not > 0"

    assert len(tup.kc_atr_min) > 0 and len(tup.kc_atr_max) > 0, "KC_ATR_MIN and KC_ATR_MAX are empty lists"

    for kc_atr_min_tmp, kc_atr_max_tmp in zip(tup.kc_atr_min, tup.kc_atr_max):
        assert kc_atr_max_tmp >= kc_atr_min_tmp, "KC_ATR_MAX is not > KC_ATR_MIN"

    if pair:
        assert tup.asset_type.lower() in ['pairs'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 2, "EXEC_TYPE should by 2"
    else:
        assert tup.asset_type.lower() in ['single'], "ASSET_TYPE is not in the list"
        assert tup.exec_type == 1, "EXEC_TYPE should by 1"


##
def get_dump_dict_pairs_reversal_vol_target_som(tup, pair=False):
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin

    ##
    DUMP_DICT['mean_median'] = tup.mean_median

    DUMP_DICT['pft_take'] = tup.pb
    DUMP_DICT['stop_loss'] = tup.sl

    DUMP_DICT['std'] = tup.std
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['market'] = tup.market

    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max

    DUMP_DICT['bb_lookback1'] = tup.bb_lookback1
    DUMP_DICT['bb_lookback2'] = tup.bb_lookback2
    DUMP_DICT['bb_lim'] = tup.bb_lim

    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    DUMP_DICT["adaptive_atr_period"] = tup.adaptive_atr_period

    ##
    DUMP_DICT['sl_atr_period'] = tup.sl_atr_period
    DUMP_DICT['atr_sl_mult'] = tup.atr_sl_mult

    ##
    DUMP_DICT['kc_atr_param'] = tup.kc_atr_param
    DUMP_DICT['kc_atr_min'] = tup.kc_atr_min
    DUMP_DICT['kc_atr_max'] = tup.kc_atr_max

    DUMP_DICT['local_stop_cap'] = tup.local_stop_cap
    DUMP_DICT['local_stop_cap_multiplier'] = tup.local_stop_cap_multiplier
    DUMP_DICT['global_cap'] = tup.global_cap

    ##
    DUMP_DICT['halflife_param'] = tup.halflife_param
    DUMP_DICT['lower_unifiedvar_level'] = tup.lower_unifiedvar_level
    DUMP_DICT['upper_unifiedvar_level'] = tup.upper_unifiedvar_level
    DUMP_DICT['vol_target'] = tup.vol_target
    DUMP_DICT['tradeable_candle_list'] = tup.tradeable_candle_list
    
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ##
    DUMP_DICT['bb_kc'] = tup.bb_kc
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()

    return DUMP_DICT


##
def get_dump_dict_pairs_reversal2_som(tup, pair=False):
    
    ##
    DUMP_DICT = {}
    
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    if pair:
        DUMP_DICT['coin1'] = tup.coin1
        DUMP_DICT['coin2'] = tup.coin2
    else:
        DUMP_DICT['coin'] = tup.coin

    ##
    DUMP_DICT['mean_median'] = tup.mean_median

    DUMP_DICT['pft_take'] = tup.pb
    DUMP_DICT['stop_loss'] = tup.sl

    DUMP_DICT['std'] = tup.std
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['market'] = tup.market

    DUMP_DICT['atr_min'] = tup.atr_min
    DUMP_DICT['atr_max'] = tup.atr_max

    DUMP_DICT['bb_lookback1'] = tup.bb_lookback1
    DUMP_DICT['bb_lookback2'] = tup.bb_lookback2
    DUMP_DICT['bb_lim'] = tup.bb_lim

    DUMP_DICT["market_signal_length_min"] = tup.market_signal_length_min
    DUMP_DICT["market_signal_length_max"] = tup.market_signal_length_max

    DUMP_DICT["adaptive_atr_period"] = tup.adaptive_atr_period

    ##
    DUMP_DICT['sl_atr_period'] = tup.sl_atr_period
    DUMP_DICT['atr_sl_mult'] = tup.atr_sl_mult

    ##
    DUMP_DICT['kc_atr_param'] = tup.kc_atr_param
    DUMP_DICT['kc_atr_min'] = tup.kc_atr_min
    DUMP_DICT['kc_atr_max'] = tup.kc_atr_max

    DUMP_DICT['local_stop_cap'] = tup.local_stop_cap
    DUMP_DICT['local_stop_cap_multiplier'] = tup.local_stop_cap_multiplier
    DUMP_DICT['global_cap'] = tup.global_cap
    
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ##
    DUMP_DICT['bb_kc'] = tup.bb_kc
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['is_live'] = tup.is_live

    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT["asset_type"] = tup.asset_type.lower()

    return DUMP_DICT



##
def all_checks_momentum_som(tup):

    assert tup.demean_rolling >= 0, "DEMEAN_ROLLING is not >= 0"
    assert tup.ma_type.lower() in ['ema'], "MA_TYPE is not in the list"
    assert tup.smoothing_rolling >= 60, "SMOOTHING_ROLLING is not >= 60"

    if tup.z_score_rolling is not None:
        assert tup.z_score_rolling > 0, "Z_SCORE_ROLLING is not > 10"        
        assert int(tup.z_score_rolling) == tup.z_score_rolling, "Z_SCORE_ROLLING is not an integer"

    ##
    if tup.factor_range_rolling_pb_limits is not None:
        assert tup.factor_range_rolling_pb_limits >= 0, "FACTOR_RANGE_ROLLING_PB_LIMITS is not >= 0"
        assert tup.pb_level >= 0, "PB_LEVEL is not >= 0"

    ##
    assert tup.file_number > 0, "FILE_NUMBER is not > 0"
    assert tup.profit_booking_model in [1, 0], "PROFIT_BOOKING_MODEL is not in the list"

    # CHeck for stategy_name
    assert tup.strategy_name == 'portfoliols', "STRATEGY_NAME is not 'portfoliols'"
    assert tup.exec_type == 2, "EXEC_TYPE is not 2"

    ##
    assert tup.factor_range_rolling_days > 0, "FACTOR_RANGE_ROLLING_DAYS is not > 0"
    assert tup.factor_range_rolling_limit > 0, "FACTOR_RANGE_ROLLING_LIMIT is not > 0"
    assert tup.factor_range_rolling_value > 0, "FACTOR_RANGE_ROLLING_VALUE is not > 0"

def get_dump_dict_momentum_som(tup):

    DUMP_DICT = {}

    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['coin'] = tup.coin
    DUMP_DICT['demean_rolling'] = tup.demean_rolling
    DUMP_DICT['ma_type'] = tup.ma_type.lower()
    DUMP_DICT['smoothing_rolling'] = tup.smoothing_rolling
    DUMP_DICT['factor_range_rolling_days'] = tup.factor_range_rolling_days
    DUMP_DICT['factor_range_rolling_limit'] = tup.factor_range_rolling_limit
    DUMP_DICT['factor_range_rolling_value'] = tup.factor_range_rolling_value
            
    if tup.z_score_rolling is not None:    
        DUMP_DICT['z_score_rolling'] = int(tup.z_score_rolling)
    
    else:
        DUMP_DICT['z_score_rolling'] = None
    
    ##
    if tup.factor_range_rolling_pb_limits is None:
        DUMP_DICT['factor_range_rolling_pb_limits'] = None
        DUMP_DICT['pb_level'] = None
    
    else:
        DUMP_DICT['factor_range_rolling_pb_limits'] = tup.factor_range_rolling_pb_limits
        DUMP_DICT['pb_level'] = tup.pb_level
    
    ##
    DUMP_DICT['file_number'] = tup.file_number
    DUMP_DICT['profit_booking_model'] = tup.profit_booking_model
    DUMP_DICT['parent_momemtum_id'] = tup.parent_momemtum_id
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['asset_class'] = tup.asset_class

    DUMP_DICT['is_live'] = tup.is_live
    DUMP_DICT['exec_type'] = tup.exec_type

    return DUMP_DICT


##
def new_sleeve_common_checks(tup, strategy_name, asset_type, long_short_ls):

    ## HOUSEKEEPING
    assert tup.strategy_name == strategy_name, f"STRATEGY_NAME is not {strategy_name}: {tup.strategy_name}"
    assert tup.asset_class == 'som', "ASSET_CLASS is not som"
    assert tup.asset_type.lower() == asset_type, f"ASSET_TYPE is not {asset_type}: {tup.asset_type}"
    assert tup.exec_type == 2, "EXEC_TYPE is not 2"
    assert tup.is_live in [0, 1], "IS_LIVE is not in the list"
    assert tup.long_short in long_short_ls, f"LONG_SHORT is not in the list: {tup.long_short}"

    ## TF / AGG_TIME / ANNF CONSISTENCY (annf is the exact derived value, not the json 2dp)
    assert tup.agg_time == f"{tup.tf}T", f"AGG_TIME does not match TF: {tup.agg_time} vs {tup.tf}"
    assert tup.agg_time in ['1T', "5T", "10T", '15T', '20T', '30T', '45T', '60T', '120T', '240T', '360T', '480T', '720T', '1440T'], f"AGG_TIME is not in the list: {tup.agg_time}"
    assert tup.annualization_days_per == 365, f"ANNUALIZATION_DAYS_PER is not 365: {tup.annualization_days_per}"
    annf_exact = math.sqrt(tup.annualization_days_per * 24 * 60 / tup.tf)
    assert abs(tup.annf - annf_exact) < 1e-6, f"ANNF is not sqrt(PER*24*60/tf): {tup.annf} vs {annf_exact}"

    ## SIZING / COSTS
    assert tup.vt_vol_target > 0, "VT_VOL_TARGET is not > 0"
    assert 0 < tup.fixed_cost_per_trade < 1e-2, f"FIXED_COST_PER_TRADE is not in range: {tup.fixed_cost_per_trade}"


##
def all_checks_directional_momentum_som(tup):

    new_sleeve_common_checks(tup, 'directional_momentum', 'single', ['long', 'short'])

    ## PARENT-ID BAND (the id <-> asset mapping is owned by the generator + the manually
    ## approved CSV — universe layout / cells-per-asset are deliberately not pinned here)
    assert DM_SOM_BAND_START <= tup.parent_stratid < DM_SOM_BAND_START + NEW_SLEEVE_BAND_WIDTH, \
        f"PARENT_STRATID outside DM band: {tup.parent_stratid}"

    ## KERNEL SCALARS (DMP_v3_2: K/X/Z/EZ/TT/T1 shared across TFs)
    assert tup.k > 0, "K is not > 0"
    assert tup.x > 0, "X is not > 0"
    assert -1 < tup.z < 0, f"Z is not in (-1, 0): {tup.z}"
    assert tup.ez >= 0, "EZ is not >= 0"
    assert tup.tt > 0, "TT is not > 0"
    assert tup.t1 > 0 and float(tup.t1) == int(tup.t1), f"T1 is not a positive whole number of candles: {tup.t1}"

    ## TRAIL LAW + SIDE MULTIPLIER (mirrors the loader's asserts)
    assert tup.dde_base == round(77 / math.sqrt(tup.tf)), \
        f"DDE_BASE does not follow round(77/sqrt(TF)): tf={tup.tf}, got {tup.dde_base}"
    m_expected = DM_SOM_M_LONG if tup.long_short == 'long' else DM_SOM_M_SHORT
    assert abs(tup.dde_mult / tup.dde_base - m_expected) < 1e-12, \
        f"DDE_MULT / DDE_BASE is not {m_expected} for side {tup.long_short}: {tup.dde_mult} / {tup.dde_base}"

    ## GLOBALS
    assert 0 < tup.slippage_per_turn < 1e-2, f"SLIPPAGE_PER_TURN is not in range: {tup.slippage_per_turn}"
    assert tup.fill_window_min == 2, f"FILL_WINDOW_MIN is not 2: {tup.fill_window_min}"
    assert tup.median_window_bars > 0, "MEDIAN_WINDOW_BARS is not > 0"
    assert tup.atr_ewm_span == 10, f"ATR_EWM_SPAN is not 10 (run_cell override, NOT prep's 14): {tup.atr_ewm_span}"
    assert tup.long_vol_ewm_span > 0, "LONG_VOL_EWM_SPAN is not > 0"
    assert tup.rv_ewm_span > 0, "RV_EWM_SPAN is not > 0"
    assert tup.rv_scale > 0, "RV_SCALE is not > 0"
    assert tup.zmed_ewm_span > 0, "ZMED_EWM_SPAN is not > 0"
    assert tup.zmed_ewm_adjust in [0, 1], f"ZMED_EWM_ADJUST is not 0/1: {tup.zmed_ewm_adjust}"

    assert isinstance(tup.rv_alloc_clip_quantiles, list), "RV_ALLOC_CLIP_QUANTILES is not a list"
    assert len(tup.rv_alloc_clip_quantiles) == 2, "RV_ALLOC_CLIP_QUANTILES is not length 2"
    assert 0 <= tup.rv_alloc_clip_quantiles[0] < tup.rv_alloc_clip_quantiles[1] <= 1, \
        f"RV_ALLOC_CLIP_QUANTILES is not 0 <= lo < hi <= 1: {tup.rv_alloc_clip_quantiles}"

    assert isinstance(tup.rv_alloc_calibration_window, list), "RV_ALLOC_CALIBRATION_WINDOW is not a list"
    assert len(tup.rv_alloc_calibration_window) == 2, "RV_ALLOC_CALIBRATION_WINDOW is not length 2"
    assert all(isinstance(x, str) for x in tup.rv_alloc_calibration_window), "RV_ALLOC_CALIBRATION_WINDOW is not a list of strings"
    assert tup.rv_alloc_calibration_window[0] < tup.rv_alloc_calibration_window[1], "RV_ALLOC_CALIBRATION_WINDOW is not ordered"

    ## R MULTIPLIER (SHORT-entry throttle) GLOBALS
    assert 0 < tup.r_floor <= tup.r_cap <= 1.0, f"R_FLOOR/R_CAP is not 0 < floor <= cap <= 1: {tup.r_floor}, {tup.r_cap}"
    assert tup.r_slope > 0, "R_SLOPE is not > 0"
    assert tup.r_med_win > 0, "R_MED_WIN is not > 0"
    assert tup.r_pct_minperiods > 0, "R_PCT_MINPERIODS is not > 0"
    assert tup.r_lag_days >= 1, "R_LAG_DAYS is not >= 1"
    assert tup.r_state_tf == 15, f"R_STATE_TF is not 15: {tup.r_state_tf}"


def get_dump_dict_directional_momentum_som(tup):

    DUMP_DICT = {}

    ## IDENTITY
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['coin'] = tup.coin
    DUMP_DICT['tf'] = tup.tf
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ## PER-TF KERNEL SCALARS
    DUMP_DICT['k'] = tup.k
    DUMP_DICT['x'] = tup.x
    DUMP_DICT['z'] = tup.z
    DUMP_DICT['ez'] = tup.ez
    DUMP_DICT['tt'] = tup.tt
    DUMP_DICT['t1'] = tup.t1
    DUMP_DICT['dde_base'] = tup.dde_base
    DUMP_DICT['dde_mult'] = tup.dde_mult
    DUMP_DICT['annf'] = tup.annf

    ## SLEEVE-WIDE GLOBALS
    DUMP_DICT['vt_vol_target'] = tup.vt_vol_target
    DUMP_DICT['fixed_cost_per_trade'] = tup.fixed_cost_per_trade
    DUMP_DICT['slippage_per_turn'] = tup.slippage_per_turn
    DUMP_DICT['fill_window_min'] = tup.fill_window_min
    DUMP_DICT['median_window_bars'] = tup.median_window_bars
    DUMP_DICT['atr_ewm_span'] = tup.atr_ewm_span
    DUMP_DICT['long_vol_ewm_span'] = tup.long_vol_ewm_span
    DUMP_DICT['rv_ewm_span'] = tup.rv_ewm_span
    DUMP_DICT['rv_scale'] = tup.rv_scale
    DUMP_DICT['zmed_ewm_span'] = tup.zmed_ewm_span
    DUMP_DICT['zmed_ewm_adjust'] = tup.zmed_ewm_adjust
    DUMP_DICT['rv_alloc_clip_quantiles'] = tup.rv_alloc_clip_quantiles
    DUMP_DICT['rv_alloc_calibration_window'] = tup.rv_alloc_calibration_window
    DUMP_DICT['annualization_days_per'] = tup.annualization_days_per

    ## R MULTIPLIER GLOBALS
    DUMP_DICT['r_floor'] = tup.r_floor
    DUMP_DICT['r_slope'] = tup.r_slope
    DUMP_DICT['r_cap'] = tup.r_cap
    DUMP_DICT['r_med_win'] = tup.r_med_win
    DUMP_DICT['r_pct_minperiods'] = tup.r_pct_minperiods
    DUMP_DICT['r_lag_days'] = tup.r_lag_days
    DUMP_DICT['r_state_tf'] = tup.r_state_tf

    ## HOUSEKEEPING
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT['asset_type'] = tup.asset_type.lower()
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


##
def all_checks_pair_relative_value_som(tup):

    new_sleeve_common_checks(tup, 'pair_relative_value', 'pairs', ['short'])

    ## PARENT-ID BAND + STRIDE (2-entry pair strategy: 4 ids per cell, base cells at
    ## +0 mod 4 — tranche-2 DB streams post at +2, the +1/+3 slots are the leg-2 ids)
    assert PRV_SOM_BAND_START <= tup.parent_stratid < PRV_SOM_BAND_START + NEW_SLEEVE_BAND_WIDTH, \
        f"PARENT_STRATID outside PRV band: {tup.parent_stratid}"
    assert (tup.parent_stratid - PRV_SOM_BAND_START) % PRV_SOM_TF_STRIDE == 0, \
        f"PARENT_STRATID is not a base (tranche-1) cell id: {tup.parent_stratid}"

    ## KERNEL SCALARS
    assert tup.z_entry > 0, "Z_ENTRY is not > 0"
    assert tup.z_thr > 0, "Z_THR is not > 0"
    assert tup.nbdev > 0, "NBDEV is not > 0"
    assert tup.x_atr > 0, "X_ATR is not > 0"

    ## GLOBALS
    assert 0 < tup.slippage_per_leg_per_turn < 1e-2, f"SLIPPAGE_PER_LEG_PER_TURN is not in range: {tup.slippage_per_leg_per_turn}"
    assert tup.sizing_vol_ewm_span > 0, "SIZING_VOL_EWM_SPAN is not > 0"
    assert tup.sec_mult > 0, "SEC_MULT is not > 0"
    assert tup.c_thr <= 0, f"C_THR is not <= 0 (corr exit is deleted in QR1_v4): {tup.c_thr}"

    assert isinstance(tup.sc_clip, list), "SC_CLIP is not a list"
    assert len(tup.sc_clip) == 2, "SC_CLIP is not length 2"
    assert 0 < tup.sc_clip[0] < tup.sc_clip[1], f"SC_CLIP is not 0 < lo < hi: {tup.sc_clip}"

    assert 0 < tup.expo_floor <= 1, f"EXPO_FLOOR is not in (0, 1]: {tup.expo_floor}"
    assert tup.expo_slope > 0, "EXPO_SLOPE is not > 0"
    assert tup.expo_win > 0, "EXPO_WIN is not > 0"

    assert tup.band_centre_ema_span > 0, "BAND_CENTRE_EMA_SPAN is not > 0"
    assert tup.band_constr in ['min', 'max'], f"BAND_CONSTR is not in the list: {tup.band_constr}"
    assert 0 < tup.atr_band_fast_len < tup.atr_band_slow_len, \
        f"ATR_BAND lens are not 0 < fast < slow: {tup.atr_band_fast_len}, {tup.atr_band_slow_len}"
    assert tup.atr_alloc_legacy_len > 0, "ATR_ALLOC_LEGACY_LEN is not > 0"

    assert tup.zn_centre_ema_span > 0, "ZN_CENTRE_EMA_SPAN is not > 0"
    assert tup.zn_vol_ewm_span > 0, "ZN_VOL_EWM_SPAN is not > 0"
    assert tup.zn_smooth_ewm_span > 0, "ZN_SMOOTH_EWM_SPAN is not > 0"
    assert 0 < tup.zn_denom_floor < 1e-6, f"ZN_DENOM_FLOOR is not a tiny positive: {tup.zn_denom_floor}"
    assert tup.zn_projection_fillna <= 0, f"ZN_PROJECTION_FILLNA is not <= 0: {tup.zn_projection_fillna}"

    assert tup.skew_n > 0, "SKEW_N is not > 0"
    assert isinstance(tup.corr_lookbacks, list), "CORR_LOOKBACKS is not a list"
    assert all(x > 0 for x in tup.corr_lookbacks), "CORR_LOOKBACKS is not all > 0"
    assert tup.med_entry_score > 0, "MED_ENTRY_SCORE is not > 0"

    assert isinstance(tup.rv_calibration_window, list), "RV_CALIBRATION_WINDOW is not a list"
    assert len(tup.rv_calibration_window) == 2, "RV_CALIBRATION_WINDOW is not length 2"
    assert tup.rv_calibration_window[0] < tup.rv_calibration_window[1] < tup.calibration_end, \
        f"RV_CALIBRATION_WINDOW/CALIBRATION_END are not ordered: {tup.rv_calibration_window}, {tup.calibration_end}"


def get_dump_dict_pairs_relative_value_som(tup):

    DUMP_DICT = {}

    ## IDENTITY
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['coin1'] = tup.coin1
    DUMP_DICT['coin2'] = tup.coin2
    DUMP_DICT['tf'] = tup.tf
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ## PER-TF KERNEL SCALARS
    DUMP_DICT['z_entry'] = tup.z_entry
    DUMP_DICT['z_thr'] = tup.z_thr
    DUMP_DICT['nbdev'] = tup.nbdev
    DUMP_DICT['x_atr'] = tup.x_atr
    DUMP_DICT['annf'] = tup.annf

    ## SLEEVE-WIDE GLOBALS
    DUMP_DICT['vt_vol_target'] = tup.vt_vol_target
    DUMP_DICT['fixed_cost_per_trade'] = tup.fixed_cost_per_trade
    DUMP_DICT['slippage_per_leg_per_turn'] = tup.slippage_per_leg_per_turn
    DUMP_DICT['sizing_vol_ewm_span'] = tup.sizing_vol_ewm_span
    DUMP_DICT['sec_mult'] = tup.sec_mult
    DUMP_DICT['c_thr'] = tup.c_thr
    DUMP_DICT['sc_clip'] = tup.sc_clip
    DUMP_DICT['expo_floor'] = tup.expo_floor
    DUMP_DICT['expo_slope'] = tup.expo_slope
    DUMP_DICT['expo_win'] = tup.expo_win
    DUMP_DICT['band_centre_ema_span'] = tup.band_centre_ema_span
    DUMP_DICT['band_constr'] = tup.band_constr
    DUMP_DICT['atr_band_fast_len'] = tup.atr_band_fast_len
    DUMP_DICT['atr_band_slow_len'] = tup.atr_band_slow_len
    DUMP_DICT['atr_alloc_legacy_len'] = tup.atr_alloc_legacy_len
    DUMP_DICT['zn_centre_ema_span'] = tup.zn_centre_ema_span
    DUMP_DICT['zn_vol_ewm_span'] = tup.zn_vol_ewm_span
    DUMP_DICT['zn_smooth_ewm_span'] = tup.zn_smooth_ewm_span
    DUMP_DICT['zn_denom_floor'] = tup.zn_denom_floor
    DUMP_DICT['zn_projection_fillna'] = tup.zn_projection_fillna
    DUMP_DICT['skew_n'] = tup.skew_n
    DUMP_DICT['corr_lookbacks'] = tup.corr_lookbacks
    DUMP_DICT['med_entry_score'] = tup.med_entry_score
    DUMP_DICT['rv_calibration_window'] = tup.rv_calibration_window
    DUMP_DICT['calibration_end'] = tup.calibration_end
    DUMP_DICT['annualization_days_per'] = tup.annualization_days_per

    ## HOUSEKEEPING
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT['asset_type'] = tup.asset_type.lower()
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


##
def all_checks_pair_momentum_som(tup):

    new_sleeve_common_checks(tup, 'pair_momentum', 'pairs', ['long'])

    ## PARENT-ID BAND + STRIDE (single-entry pair strategy: 2 ids per cell, base cells
    ## at +0 mod 2 — the +1 slot is the leg-2 id used downstream)
    assert PM_SOM_BAND_START <= tup.parent_stratid < PM_SOM_BAND_START + NEW_SLEEVE_BAND_WIDTH, \
        f"PARENT_STRATID outside PM band: {tup.parent_stratid}"
    assert (tup.parent_stratid - PM_SOM_BAND_START) % PM_SOM_TF_STRIDE == 0, \
        f"PARENT_STRATID is not a base (leg-1) cell id: {tup.parent_stratid}"

    ## KERNEL SCALARS
    assert tup.k > 0, "K is not > 0"
    assert tup.x > 0, "X is not > 0"
    assert -1 < tup.z < 0, f"Z is not in (-1, 0): {tup.z}"
    assert tup.ez <= 0, f"EZ is not <= 0: {tup.ez}"
    assert tup.tt > 0, "TT is not > 0"
    assert tup.t1 > 0 and float(tup.t1) == int(tup.t1), f"T1 is not a positive whole number of candles: {tup.t1}"
    assert tup.dde > 0, "DDE is not > 0"

    ## GLOBALS
    assert tup.grace >= 0, "GRACE is not >= 0"
    assert 0 < tup.slippage_per_leg_per_turn < 1e-2, f"SLIPPAGE_PER_LEG_PER_TURN is not in range: {tup.slippage_per_leg_per_turn}"
    assert tup.median_window_bars > 0, "MEDIAN_WINDOW_BARS is not > 0"
    assert tup.atr_ewm_span == 14, f"ATR_EWM_SPAN is not 14 (B1 uses 14, unlike DMP's 10): {tup.atr_ewm_span}"
    assert tup.long_vol_ewm_span > 0, "LONG_VOL_EWM_SPAN is not > 0"
    assert tup.rv_ewm_span > 0, "RV_EWM_SPAN is not > 0"
    assert tup.rv_scale > 0, "RV_SCALE is not > 0"
    assert tup.zmed_ewm_span > 0, "ZMED_EWM_SPAN is not > 0"
    assert tup.zmed_ewm_adjust in [0, 1], f"ZMED_EWM_ADJUST is not 0/1: {tup.zmed_ewm_adjust}"

    assert isinstance(tup.rv_alloc_clip_quantiles, list), "RV_ALLOC_CLIP_QUANTILES is not a list"
    assert len(tup.rv_alloc_clip_quantiles) == 2, "RV_ALLOC_CLIP_QUANTILES is not length 2"
    assert 0 <= tup.rv_alloc_clip_quantiles[0] < tup.rv_alloc_clip_quantiles[1] <= 1, \
        f"RV_ALLOC_CLIP_QUANTILES is not 0 <= lo < hi <= 1: {tup.rv_alloc_clip_quantiles}"

    assert isinstance(tup.rv_alloc_calibration_window, list), "RV_ALLOC_CALIBRATION_WINDOW is not a list"
    assert len(tup.rv_alloc_calibration_window) == 2, "RV_ALLOC_CALIBRATION_WINDOW is not length 2"
    assert tup.rv_alloc_calibration_window[0] < tup.rv_alloc_calibration_window[1], "RV_ALLOC_CALIBRATION_WINDOW is not ordered"

    ## R MULTIPLIER GLOBALS (uncapped in B1 — no r_cap key by design)
    assert tup.r_floor > 0, "R_FLOOR is not > 0"
    assert tup.r_slope > 0, "R_SLOPE is not > 0"
    assert tup.r_med_win > 0, "R_MED_WIN is not > 0"
    assert tup.r_pct_minperiods > 0, "R_PCT_MINPERIODS is not > 0"
    assert tup.r_lag_days >= 1, "R_LAG_DAYS is not >= 1"
    assert tup.r_state_tf == 15, f"R_STATE_TF is not 15: {tup.r_state_tf}"


def get_dump_dict_pairs_momentum_som(tup):

    DUMP_DICT = {}

    ## IDENTITY
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['coin1'] = tup.coin1
    DUMP_DICT['coin2'] = tup.coin2
    DUMP_DICT['tf'] = tup.tf
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ## PER-TF KERNEL SCALARS
    DUMP_DICT['k'] = tup.k
    DUMP_DICT['x'] = tup.x
    DUMP_DICT['z'] = tup.z
    DUMP_DICT['ez'] = tup.ez
    DUMP_DICT['tt'] = tup.tt
    DUMP_DICT['t1'] = tup.t1
    DUMP_DICT['dde'] = tup.dde
    DUMP_DICT['annf'] = tup.annf

    ## SLEEVE-WIDE GLOBALS
    DUMP_DICT['vt_vol_target'] = tup.vt_vol_target
    DUMP_DICT['grace'] = tup.grace
    DUMP_DICT['fixed_cost_per_trade'] = tup.fixed_cost_per_trade
    DUMP_DICT['slippage_per_leg_per_turn'] = tup.slippage_per_leg_per_turn
    DUMP_DICT['median_window_bars'] = tup.median_window_bars
    DUMP_DICT['atr_ewm_span'] = tup.atr_ewm_span
    DUMP_DICT['long_vol_ewm_span'] = tup.long_vol_ewm_span
    DUMP_DICT['rv_ewm_span'] = tup.rv_ewm_span
    DUMP_DICT['rv_scale'] = tup.rv_scale
    DUMP_DICT['zmed_ewm_span'] = tup.zmed_ewm_span
    DUMP_DICT['zmed_ewm_adjust'] = tup.zmed_ewm_adjust
    DUMP_DICT['rv_alloc_clip_quantiles'] = tup.rv_alloc_clip_quantiles
    DUMP_DICT['rv_alloc_calibration_window'] = tup.rv_alloc_calibration_window
    DUMP_DICT['annualization_days_per'] = tup.annualization_days_per

    ## R MULTIPLIER GLOBALS
    DUMP_DICT['r_floor'] = tup.r_floor
    DUMP_DICT['r_slope'] = tup.r_slope
    DUMP_DICT['r_med_win'] = tup.r_med_win
    DUMP_DICT['r_pct_minperiods'] = tup.r_pct_minperiods
    DUMP_DICT['r_lag_days'] = tup.r_lag_days
    DUMP_DICT['r_state_tf'] = tup.r_state_tf

    ## HOUSEKEEPING
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT['asset_type'] = tup.asset_type.lower()
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT


##
def all_checks_pair_lead_lag_som(tup):

    new_sleeve_common_checks(tup, 'pair_lead_lag', 'pairs', ['long'])

    ## PARENT-ID BAND + STRIDE (single-entry pair strategy: 2 ids per cell, base cells
    ## at +0 mod 2 — the +1 slot is the leg-2 id used downstream)
    assert PLL_SOM_BAND_START <= tup.parent_stratid < PLL_SOM_BAND_START + NEW_SLEEVE_BAND_WIDTH, \
        f"PARENT_STRATID outside PLL band: {tup.parent_stratid}"
    assert (tup.parent_stratid - PLL_SOM_BAND_START) % PLL_SOM_TF_STRIDE == 0, \
        f"PARENT_STRATID is not a base (leg-1) cell id: {tup.parent_stratid}"

    ## KERNEL SCALARS (c_thr is ACTIVE in QR31, unlike QR1)
    assert tup.nbdev > 0, "NBDEV is not > 0"
    assert tup.z_thr >= 0, "Z_THR is not >= 0"
    assert tup.x_atr > 0, "X_ATR is not > 0"
    assert tup.c_thr >= 0, "C_THR is not >= 0"

    ## GLOBALS
    assert 0 < tup.slippage_per_leg_per_turn < 1e-2, f"SLIPPAGE_PER_LEG_PER_TURN is not in range: {tup.slippage_per_leg_per_turn}"
    assert tup.ema_span > 0, "EMA_SPAN is not > 0"
    assert tup.z_atr_len > 0, "Z_ATR_LEN is not > 0"
    assert tup.z_ema_len > 0, "Z_EMA_LEN is not > 0"
    assert tup.entry_z_gate >= 0, "ENTRY_Z_GATE is not >= 0"
    assert tup.z_projection_fillna <= 0, f"Z_PROJECTION_FILLNA is not <= 0: {tup.z_projection_fillna}"

    assert isinstance(tup.corr_lookbacks, list), "CORR_LOOKBACKS is not a list"
    assert all(x > 0 for x in tup.corr_lookbacks), "CORR_LOOKBACKS is not all > 0"
    assert 0 <= tup.corr_fillna <= 1, f"CORR_FILLNA is not in [0, 1]: {tup.corr_fillna}"

    assert 0 < tup.atr_band_fast_len < tup.atr_band_slow_len, \
        f"ATR_BAND lens are not 0 < fast < slow: {tup.atr_band_fast_len}, {tup.atr_band_slow_len}"
    assert tup.sizing_vol_ewm_span > 0, "SIZING_VOL_EWM_SPAN is not > 0"
    assert tup.sizing_vol_scale_ref_atr_len > 0, "SIZING_VOL_SCALE_REF_ATR_LEN is not > 0"
    assert tup.mult_cap > 0, "MULT_CAP is not > 0"

    assert isinstance(tup.alloc_outer_clip, list), "ALLOC_OUTER_CLIP is not a list"
    assert len(tup.alloc_outer_clip) == 2, "ALLOC_OUTER_CLIP is not length 2"
    assert 0 <= tup.alloc_outer_clip[0] < tup.alloc_outer_clip[1], \
        f"ALLOC_OUTER_CLIP is not 0 <= lo < hi: {tup.alloc_outer_clip}"

    ## KERNEL FLAGS (frozen QR31_v2 second-entry/clock machinery)
    assert tup.sec_mode in [0, 1, 2], f"SEC_MODE is not in the list: {tup.sec_mode}"
    assert tup.sec_delay_min >= 0, "SEC_DELAY_MIN is not >= 0"
    assert tup.cooldown_min >= 0, "COOLDOWN_MIN is not >= 0"
    assert tup.arm_expiry_min >= 0, "ARM_EXPIRY_MIN is not >= 0"
    assert tup.arm_always in [0, 1], "ARM_ALWAYS is not 0/1"
    assert tup.sec_off in [0, 1], "SEC_OFF is not 0/1"
    assert tup.clock_minutes >= 0, "CLOCK_MINUTES is not >= 0"
    assert tup.use_override in [0, 1], "USE_OVERRIDE is not 0/1"
    assert tup.rearm_off in [0, 1], "REARM_OFF is not 0/1"
    assert tup.entry_c_threshold < 0, f"ENTRY_C_THRESHOLD is not < 0 (disabled = -1e18): {tup.entry_c_threshold}"
    assert tup.profit_target_tp > 0, "PROFIT_TARGET_TP is not > 0"

    assert isinstance(tup.calibration_window, list), "CALIBRATION_WINDOW is not a list"
    assert len(tup.calibration_window) == 2, "CALIBRATION_WINDOW is not length 2"
    assert tup.calibration_window[0] < tup.calibration_window[1] < tup.calibration_end, \
        f"CALIBRATION_WINDOW/CALIBRATION_END are not ordered: {tup.calibration_window}, {tup.calibration_end}"


def get_dump_dict_pairs_lead_lag_som(tup):

    DUMP_DICT = {}

    ## IDENTITY
    DUMP_DICT['parent_stratid'] = tup.parent_stratid
    DUMP_DICT['coin1'] = tup.coin1
    DUMP_DICT['coin2'] = tup.coin2
    DUMP_DICT['tf'] = tup.tf
    DUMP_DICT['agg_time'] = tup.agg_time
    DUMP_DICT['long_only'] = 1 if tup.long_short == 'long' else 0

    ## PER-TF KERNEL SCALARS
    DUMP_DICT['nbdev'] = tup.nbdev
    DUMP_DICT['z_thr'] = tup.z_thr
    DUMP_DICT['x_atr'] = tup.x_atr
    DUMP_DICT['c_thr'] = tup.c_thr
    DUMP_DICT['annf'] = tup.annf

    ## SLEEVE-WIDE GLOBALS
    DUMP_DICT['vt_vol_target'] = tup.vt_vol_target
    DUMP_DICT['fixed_cost_per_trade'] = tup.fixed_cost_per_trade
    DUMP_DICT['slippage_per_leg_per_turn'] = tup.slippage_per_leg_per_turn
    DUMP_DICT['ema_span'] = tup.ema_span
    DUMP_DICT['z_atr_len'] = tup.z_atr_len
    DUMP_DICT['z_ema_len'] = tup.z_ema_len
    DUMP_DICT['entry_z_gate'] = tup.entry_z_gate
    DUMP_DICT['z_projection_fillna'] = tup.z_projection_fillna
    DUMP_DICT['corr_lookbacks'] = tup.corr_lookbacks
    DUMP_DICT['corr_fillna'] = tup.corr_fillna
    DUMP_DICT['atr_band_fast_len'] = tup.atr_band_fast_len
    DUMP_DICT['atr_band_slow_len'] = tup.atr_band_slow_len
    DUMP_DICT['sizing_vol_ewm_span'] = tup.sizing_vol_ewm_span
    DUMP_DICT['sizing_vol_scale_ref_atr_len'] = tup.sizing_vol_scale_ref_atr_len
    DUMP_DICT['mult_cap'] = tup.mult_cap
    DUMP_DICT['alloc_outer_clip'] = tup.alloc_outer_clip
    DUMP_DICT['sec_mode'] = tup.sec_mode
    DUMP_DICT['sec_delay_min'] = tup.sec_delay_min
    DUMP_DICT['cooldown_min'] = tup.cooldown_min
    DUMP_DICT['arm_expiry_min'] = tup.arm_expiry_min
    DUMP_DICT['arm_always'] = tup.arm_always
    DUMP_DICT['sec_off'] = tup.sec_off
    DUMP_DICT['clock_minutes'] = tup.clock_minutes
    DUMP_DICT['use_override'] = tup.use_override
    DUMP_DICT['rearm_off'] = tup.rearm_off
    DUMP_DICT['entry_c_threshold'] = tup.entry_c_threshold
    DUMP_DICT['profit_target_tp'] = tup.profit_target_tp
    DUMP_DICT['calibration_window'] = tup.calibration_window
    DUMP_DICT['calibration_end'] = tup.calibration_end
    DUMP_DICT['annualization_days_per'] = tup.annualization_days_per

    ## HOUSEKEEPING
    DUMP_DICT['strategy_name'] = tup.strategy_name
    DUMP_DICT['asset_class'] = tup.asset_class.lower()
    DUMP_DICT['asset_type'] = tup.asset_type.lower()
    DUMP_DICT['exec_type'] = tup.exec_type
    DUMP_DICT['is_live'] = tup.is_live

    return DUMP_DICT

