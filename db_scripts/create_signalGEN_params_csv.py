"""Build the dump-ready CSV for `dump_parentID_signalGEN_params.py` from a sleeve's
frozen production bundle (params.json) + its live loader in signal_generation_crypto.

The live loader (`build_<sleeve>_parameter_dict`) is the source of truth: it is imported
by file path and called per universe unit, so the CSV inherits its internal asserts
(dde_mult law, annf derivation, universe membership, side order) and cannot drift from
what the live process computes. Nothing about the universe (composition, order, TFs,
cells per asset/pair) is pinned here — it all comes from the bundle, and units may have
different cell counts.

Per-unit LOCAL parent ids are packed into the sleeve's GLOBAL band CUMULATIVELY: unit #0
(bundle universe order) starts at the band base; each unit's block spans
(max local offset + per-cell id stride) ids, and the next unit starts right after it.
Strides follow the house convention: 2-entry pair strategies reserve 4 ids per cell
(tranche-2 posts at +2, +1/+3 are the leg-2 slots), single-entry pair strategies reserve
2 (+1 is the leg-2 slot).

Band map: 10000001 directional_momentum · 30000001 pair_relative_value ·
          40000001 pair_momentum · 50000001 pair_lead_lag

RUN DIR: /home/rocky/codebase/crypto-infra/db_scripts  (conda env py_infra)
python create_signalGEN_params_csv.py --sleeve directional_momentum --output_file /home/rocky/live_trading_models/directional_momentum_signalGEN_params.csv

Offline: no DB, no S3, no env vars. Deterministic: pure function of the frozen
params.json + the loader; re-runs are byte-identical. The printed unit -> id-range map
is the review surface: the CSV must be manually approved before it is dumped.
"""

import argparse
import importlib.util
import json
import os

import pandas as pd

SLEEVE_SPECS = {
    "directional_momentum": {
        "band_base": 10000001,
        "params_path": "/home/rocky/crypto_sims/directional_momentum_production/params.json",
        "utils_rel_path": "last_line_utils/directional_momentum_utils/directional_momentum_utils.py",
        "builder": "build_directional_momentum_parameter_dict",
        "start_id_const": "DIRECTIONAL_MOMENTUM_START_PARENT_ID",
        "strategy_name": "directional_momentum",
    },
    "pair_relative_value": {
        "band_base": 30000001,
        "params_path": "/home/rocky/crypto_sims/pair_relative_value_production/params.json",
        "utils_rel_path": "last_line_utils/pair_relative_value_utils/pair_relative_value_utils.py",
        "builder": "build_pair_relative_value_parameter_dict",
        "start_id_const": "PAIR_RELATIVE_VALUE_START_PARENT_ID",
        "strategy_name": "pair_relative_value",
    },
    "pair_momentum": {
        "band_base": 40000001,
        "params_path": "/home/rocky/crypto_sims/pair_momentum_production/params.json",
        "utils_rel_path": "last_line_utils/pair_momentum_utils/pair_momentum_utils.py",
        "builder": "build_pair_momentum_parameter_dict",
        "start_id_const": "PAIR_MOMENTUM_START_PARENT_ID",
        "strategy_name": "pair_momentum",
    },
    "pair_lead_lag": {
        "band_base": 50000001,
        "params_path": "/home/rocky/crypto_sims/pair_lead_lag_production/params.json",
        "utils_rel_path": "last_line_utils/pair_lead_lag_utils/pair_lead_lag_utils.py",
        "builder": "build_pair_lead_lag_parameter_dict",
        "start_id_const": "PAIR_LEAD_LAG_START_PARENT_ID",
        "strategy_name": "pair_lead_lag",
    },
}

BAND_WIDTH = 10000000

## Column contracts of the matching --type blocks in dump_parentID_signalGEN_params.py.
## Headers are emitted final/lowercase (RENAME_COL_DICT = {} on the dump side).
DM_COL_LS = ["parent_stratid", "coin", "tf", "agg_time", "long_short",
             "k", "x", "z", "ez", "tt", "t1", "dde_base", "dde_mult", "annf",
             "vt_vol_target", "fixed_cost_per_trade", "slippage_per_turn", "fill_window_min",
             "median_window_bars", "atr_ewm_span", "long_vol_ewm_span", "rv_ewm_span", "rv_scale",
             "zmed_ewm_span", "zmed_ewm_adjust", "rv_alloc_clip_quantiles", "rv_alloc_calibration_window",
             "annualization_days_per", "r_floor", "r_slope", "r_cap", "r_med_win", "r_pct_minperiods",
             "r_lag_days", "r_state_tf", "strategy_name", "asset_class", "asset_type", "exec_type", "is_live"]

PRV_COL_LS = ["parent_stratid", "coin1", "coin2", "tf", "agg_time", "long_short",
              "z_entry", "z_thr", "nbdev", "x_atr", "annf",
              "vt_vol_target", "fixed_cost_per_trade", "slippage_per_leg_per_turn",
              "sizing_vol_ewm_span", "sec_mult", "c_thr", "sc_clip",
              "expo_floor", "expo_slope", "expo_win",
              "band_centre_ema_span", "band_constr", "atr_band_fast_len", "atr_band_slow_len",
              "atr_alloc_legacy_len", "zn_centre_ema_span", "zn_vol_ewm_span", "zn_smooth_ewm_span",
              "zn_denom_floor", "zn_projection_fillna", "skew_n", "corr_lookbacks", "med_entry_score",
              "rv_calibration_window", "calibration_end", "annualization_days_per",
              "strategy_name", "asset_class", "asset_type", "exec_type", "is_live"]

PM_COL_LS = ["parent_stratid", "coin1", "coin2", "tf", "agg_time", "long_short",
             "k", "x", "z", "ez", "tt", "t1", "dde", "annf",
             "vt_vol_target", "grace", "fixed_cost_per_trade", "slippage_per_leg_per_turn",
             "median_window_bars", "atr_ewm_span", "long_vol_ewm_span", "rv_ewm_span", "rv_scale",
             "zmed_ewm_span", "zmed_ewm_adjust", "rv_alloc_clip_quantiles", "rv_alloc_calibration_window",
             "annualization_days_per", "r_floor", "r_slope", "r_med_win", "r_pct_minperiods",
             "r_lag_days", "r_state_tf", "strategy_name", "asset_class", "asset_type", "exec_type", "is_live"]

PLL_COL_LS = ["parent_stratid", "coin1", "coin2", "tf", "agg_time", "long_short",
              "nbdev", "z_thr", "x_atr", "c_thr", "annf",
              "vt_vol_target", "fixed_cost_per_trade", "slippage_per_leg_per_turn",
              "ema_span", "z_atr_len", "z_ema_len", "entry_z_gate", "z_projection_fillna",
              "corr_lookbacks", "corr_fillna", "atr_band_fast_len", "atr_band_slow_len",
              "sizing_vol_ewm_span", "sizing_vol_scale_ref_atr_len", "mult_cap", "alloc_outer_clip",
              "sec_mode", "sec_delay_min", "cooldown_min", "arm_expiry_min", "arm_always", "sec_off",
              "clock_minutes", "use_override", "rearm_off", "entry_c_threshold", "profit_target_tp",
              "calibration_window", "calibration_end", "annualization_days_per",
              "strategy_name", "asset_class", "asset_type", "exec_type", "is_live"]


def to_perp(sym):
    assert sym.endswith("USDT"), sym
    return f"{sym[:-4]}-USDT.PERP"


def load_module(path):
    spec = importlib.util.spec_from_file_location("sleeve_utils", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def housekeeping(spec, is_live, asset_type):
    return {"strategy_name": spec["strategy_name"], "asset_class": "som",
            "asset_type": asset_type, "exec_type": 2, "is_live": is_live}


def unit_span(local_pids, start_id):
    """Ids a unit's block reserves: max local offset + the per-cell id stride (inferred
    from the local layout so it works for stride 1/2/4 and any cell count)."""
    offs = sorted(p - start_id for p in local_pids)
    gap = min(b - a for a, b in zip(offs, offs[1:])) if len(offs) > 1 else 1
    return offs[-1] + gap


def iter_packed_cells(spec, mod, payload):
    """Yield (global_pid, unit, tuple) walking the bundle universe in its frozen order,
    packing each unit's block cumulatively right after the previous one."""
    universe = payload["universe"]
    units = ([tuple(p) for p in universe["pairs_leg1_leg2"]] if "pairs_leg1_leg2" in universe
             else list(universe["assets"]))
    start_id = getattr(mod, spec["start_id_const"])
    assert start_id == spec["band_base"], (start_id, spec["band_base"])
    builder = getattr(mod, spec["builder"])

    unit_base = spec["band_base"]
    id_map = []
    for unit in units:
        pdict = builder(*unit) if isinstance(unit, tuple) else builder(unit)
        span = unit_span(pdict.keys(), start_id)
        for local_pid in sorted(pdict):
            yield unit_base + (local_pid - start_id), unit, pdict[local_pid]
        id_map.append((unit, unit_base, unit_base + span - 1, len(pdict)))
        unit_base += span
    assert unit_base <= spec["band_base"] + BAND_WIDTH, "sleeve overflows its band"

    print(f"{spec['strategy_name']} ({payload['strategy']}) id map — unit: block [cells]:")
    for unit, lo, hi, n in id_map:
        name = "_".join(unit) if isinstance(unit, tuple) else unit
        print(f"  {name}: {lo}..{hi} [{n}]")


def assert_shared_globals(state, cfg, per_unit_keys):
    """The sleeve-wide part of strategy_config must be identical across every unit."""
    cfg_globals = {k: v for k, v in cfg.items() if k not in per_unit_keys}
    if state.get("shared") is None:
        state["shared"] = cfg_globals
    assert cfg_globals == state["shared"], "strategy_config differs across units"


def build_rows_directional_momentum(spec, mod, payload, is_live):
    g = payload["global_constants"]
    rows, state = [], {}
    for gpid, sym, t in iter_packed_cells(spec, mod, payload):
        per_tf = payload["params_per_TF"][str(t.tf)]
        cfg = t.strategy_config
        assert_shared_globals(state, cfg, ("asset", "slippage_per_turn", "params_path",
                                           "data_dir", "rv_alloc_bounds_path", "r_state_path"))
        rows.append({
            "parent_stratid": gpid,
            "coin": to_perp(t.coin1), "tf": t.tf, "agg_time": t.agg_time,
            "long_short": t.side.lower(),
            "k": t.K, "x": t.X, "z": t.Z, "ez": t.EZ, "tt": t.TT, "t1": t.T1,
            "dde_base": float(per_tf["DDE_base"]), "dde_mult": t.dde_mult, "annf": t.annf,
            "vt_vol_target": cfg["VT"],
            "fixed_cost_per_trade": cfg["txn_cost"],
            "slippage_per_turn": cfg["slippage_per_turn"],
            "fill_window_min": cfg["fill_window_min"],
            "median_window_bars": cfg["median_window_bars"],
            "atr_ewm_span": cfg["atr_ewm_span"],
            "long_vol_ewm_span": cfg["long_vol_ewm_span"],
            "rv_ewm_span": cfg["rv_ewm_span"],
            "rv_scale": cfg["rv_scale"],
            "zmed_ewm_span": cfg["zmed_ewm_span"],
            ## int 0/1, not a bool: submodel_parameters rows carry no JSON booleans
            "zmed_ewm_adjust": int(cfg["zmed_ewm_adjust"]),
            "rv_alloc_clip_quantiles": cfg["rv_alloc_clip_quantiles"],
            "rv_alloc_calibration_window": cfg["rv_alloc_calibration_window"],
            "annualization_days_per": cfg["annualization_days_PER"],
            ## R overlay globals ride the row from params.json directly — live receives
            ## R as a nightly artifact, so the loader tuple does not carry them.
            "r_floor": g["R_FLOOR"], "r_slope": g["R_SLOPE"], "r_cap": g["R_CAP"],
            "r_med_win": g["R_MED_WIN"], "r_pct_minperiods": g["R_PCT_MINPERIODS"],
            "r_lag_days": g["R_LAG_DAYS"], "r_state_tf": g["R_STATE_TF"],
            **housekeeping(spec, is_live, "single"),
        })
    return rows


def build_rows_pair_relative_value(spec, mod, payload, is_live):
    """Only the base (tranche-1) cells get rows: live.py posts the tranche-2 DB stream at
    parent_id + 2, and the house convention (legacy reversal pairs) stores only base ids
    — consumers derive +2 themselves."""
    rows, state = [], {}
    med_entry_score = float(payload["entry_quality_score"]["med_entry_score"])
    for gpid, (sym1, sym2), t in iter_packed_cells(spec, mod, payload):
        cfg = t.strategy_config
        assert_shared_globals(state, cfg, ("asset", "pair_asset", "slippage_per_leg_per_turn",
                                           "params_path", "data_dir", "entry_score_model_path"))
        rows.append({
            "parent_stratid": gpid,
            "coin1": to_perp(t.coin1), "coin2": to_perp(t.coin2),
            "tf": t.tf, "agg_time": t.agg_time,
            "long_short": "short",       # short_only sleeve
            "z_entry": t.z_entry, "z_thr": t.z_thr, "nbdev": t.nbdev,
            "x_atr": t.x_atr, "annf": t.annf,
            "vt_vol_target": cfg["VT"],
            "fixed_cost_per_trade": cfg["txn_cost"],
            "slippage_per_leg_per_turn": cfg["slippage_per_leg_per_turn"],
            "sizing_vol_ewm_span": cfg["sizing_vol_ewm_span"],
            "sec_mult": cfg["SEC_MULT"], "c_thr": cfg["C_THR"], "sc_clip": cfg["SC_CLIP"],
            "expo_floor": cfg["EXPO_FLOOR"], "expo_slope": cfg["EXPO_SLOPE"], "expo_win": cfg["EXPO_WIN"],
            "band_centre_ema_span": cfg["band_centre_ema_span"],
            "band_constr": cfg["band_constr"],
            "atr_band_fast_len": cfg["atr_band_fast_len"],
            "atr_band_slow_len": cfg["atr_band_slow_len"],
            "atr_alloc_legacy_len": cfg["atr_alloc_legacy_len"],
            "zn_centre_ema_span": cfg["zn_centre_ema_span"],
            "zn_vol_ewm_span": cfg["zn_vol_ewm_span"],
            "zn_smooth_ewm_span": cfg["zn_smooth_ewm_span"],
            "zn_denom_floor": cfg["zn_denom_floor"],
            "zn_projection_fillna": cfg["zn_projection_fillna"],
            "skew_n": cfg["SKEW_N"], "corr_lookbacks": cfg["corr_lookbacks"],
            "med_entry_score": med_entry_score,
            "rv_calibration_window": cfg["rv_calibration_window"],
            "calibration_end": cfg["CALIBRATION_END"],
            "annualization_days_per": cfg["annualization_days_PER"],
            **housekeeping(spec, is_live, "pairs"),
        })
    return rows


def build_rows_pair_momentum(spec, mod, payload, is_live):
    g = payload["global_constants"]
    assert "R_CAP" not in g, "B1's R multiplier is uncapped — an R_CAP in the bundle means the contract changed"
    rows, state = [], {}
    for gpid, (sym1, sym2), t in iter_packed_cells(spec, mod, payload):
        cfg = t.strategy_config
        assert_shared_globals(state, cfg, ("asset", "pair_asset", "slippage_per_leg_per_turn",
                                           "params_path", "data_dir", "rv_alloc_bounds_path", "r_state_path"))
        rows.append({
            "parent_stratid": gpid,
            "coin1": to_perp(t.coin1), "coin2": to_perp(t.coin2),
            "tf": t.tf, "agg_time": t.agg_time,
            "long_short": "long",        # long_only sleeve
            "k": t.K, "x": t.X, "z": t.Z, "ez": t.EZ, "tt": t.TT, "t1": t.T1,
            "dde": t.DDE, "annf": t.annf,
            "vt_vol_target": cfg["VT"], "grace": cfg["GRACE"],
            "fixed_cost_per_trade": cfg["txn_cost"],
            "slippage_per_leg_per_turn": cfg["slippage_per_leg_per_turn"],
            "median_window_bars": cfg["median_window_bars"],
            "atr_ewm_span": cfg["atr_ewm_span"],
            "long_vol_ewm_span": cfg["long_vol_ewm_span"],
            "rv_ewm_span": cfg["rv_ewm_span"],
            "rv_scale": cfg["rv_scale"],
            "zmed_ewm_span": cfg["zmed_ewm_span"],
            "zmed_ewm_adjust": int(cfg["zmed_ewm_adjust"]),
            "rv_alloc_clip_quantiles": cfg["rv_alloc_clip_quantiles"],
            "rv_alloc_calibration_window": cfg["rv_alloc_calibration_window"],
            "annualization_days_per": cfg["annualization_days_PER"],
            "r_floor": g["R_FLOOR"], "r_slope": g["R_SLOPE"],
            "r_med_win": g["R_MED_WIN"], "r_pct_minperiods": g["R_PCT_MINPERIODS"],
            "r_lag_days": g["R_LAG_DAYS"], "r_state_tf": g["R_STATE_TF"],
            **housekeeping(spec, is_live, "pairs"),
        })
    return rows


def build_rows_pair_lead_lag(spec, mod, payload, is_live):
    g = payload["global_constants"]
    rows, state = [], {}
    for gpid, (sym1, sym2), t in iter_packed_cells(spec, mod, payload):
        cfg = t.strategy_config
        assert_shared_globals(state, cfg, ("asset", "pair_asset", "slippage_per_leg_per_turn",
                                           "params_path", "data_dir", "activity_counts_path",
                                           "qr31_cell_constants_path", "mult_daily_path"))
        rows.append({
            "parent_stratid": gpid,
            "coin1": to_perp(t.coin1), "coin2": to_perp(t.coin2),
            "tf": t.tf, "agg_time": t.agg_time,
            "long_short": "long",        # long_only sleeve
            "nbdev": t.nbdev, "z_thr": t.z_thr, "x_atr": t.x_atr, "c_thr": t.c_thr,
            "annf": t.annf,
            "vt_vol_target": cfg["VT"],
            "fixed_cost_per_trade": cfg["txn_cost"],
            "slippage_per_leg_per_turn": cfg["slippage_per_leg_per_turn"],
            "ema_span": cfg["EMA_SPAN"], "z_atr_len": cfg["Z_ATR_LEN"], "z_ema_len": cfg["Z_EMA_LEN"],
            "entry_z_gate": cfg["entry_z_gate"],
            "z_projection_fillna": cfg["z_projection_fillna"],
            "corr_lookbacks": cfg["corr_lookbacks"], "corr_fillna": cfg["corr_fillna"],
            "atr_band_fast_len": cfg["atr_band_fast_len"],
            "atr_band_slow_len": cfg["atr_band_slow_len"],
            "sizing_vol_ewm_span": cfg["sizing_vol_ewm_span"],
            ## consumed by the qr31_cell_constants builder, not the loader tuple
            "sizing_vol_scale_ref_atr_len": g["sizing_vol_scale_ref_atr_len"],
            "mult_cap": cfg["MULT_CAP"], "alloc_outer_clip": cfg["alloc_outer_clip"],
            "sec_mode": cfg["sec_mode"], "sec_delay_min": cfg["sec_delay_min"],
            "cooldown_min": cfg["cooldown_min"], "arm_expiry_min": cfg["arm_expiry_min"],
            "arm_always": cfg["arm_always"], "sec_off": cfg["sec_off"],
            "clock_minutes": cfg["clock_minutes"], "use_override": cfg["use_override"],
            "rearm_off": cfg["rearm_off"],
            "entry_c_threshold": cfg["entry_c_threshold"],
            "profit_target_tp": cfg["profit_target_tp"],
            "calibration_window": cfg["calibration_window"],
            "calibration_end": cfg["CALIBRATION_END"],
            "annualization_days_per": cfg["annualization_days_PER"],
            **housekeeping(spec, is_live, "pairs"),
        })
    return rows


BUILDERS = {
    "directional_momentum": (build_rows_directional_momentum, DM_COL_LS),
    "pair_relative_value": (build_rows_pair_relative_value, PRV_COL_LS),
    "pair_momentum": (build_rows_pair_momentum, PM_COL_LS),
    "pair_lead_lag": (build_rows_pair_lead_lag, PLL_COL_LS),
}

## Base cells sit at +0 modulo the sleeve's per-cell id stride (house convention:
## 2-entry pairs 4, single-entry pairs 2, DM dense).
CELL_STRIDE = {"directional_momentum": 1, "pair_relative_value": 4,
               "pair_momentum": 2, "pair_lead_lag": 2}


def verify(df, sleeve, spec, payload):
    assert df["parent_stratid"].is_unique, "parent_stratid not unique"
    assert (df["parent_stratid"] >= spec["band_base"]).all(), "id below band base"
    assert (df["parent_stratid"] < spec["band_base"] + BAND_WIDTH).all(), "id beyond band"
    assert ((df["parent_stratid"] - spec["band_base"]) % CELL_STRIDE[sleeve] == 0).all(), \
        "non-base cell id emitted"

    ## every unit's rows are one contiguous stride-spaced block, blocks in universe order
    key_cols = ["coin"] if "coin" in df.columns else ["coin1", "coin2"]
    seen_last = spec["band_base"] - 1
    for _, blk in df.groupby(df[key_cols].agg("_".join, axis=1), sort=False):
        ids = blk["parent_stratid"].sort_values().tolist()
        assert ids[0] > seen_last, "unit blocks overlap or are out of order"
        assert ids == list(range(ids[0], ids[-1] + 1, CELL_STRIDE[sleeve])), ids
        seen_last = ids[-1]

    for tf, grp in df.groupby("tf"):
        assert (abs(grp["annf"] - payload["params_per_TF"][str(tf)]["annf"]) < 0.01).all(), tf

    if sleeve == "directional_momentum":
        m = df["long_short"].map({"long": 4.0, "short": 1.5})
        assert (df["dde_mult"] == df["dde_base"] * m).all(), "dde_mult != dde_base * M_side"
    else:
        assert (df["long_short"] == ("short" if sleeve == "pair_relative_value" else "long")).all()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sleeve", required=True, type=str, choices=sorted(SLEEVE_SPECS))
    parser.add_argument("--output_file", required=True, type=str)
    parser.add_argument("--sig_gen_repo", default="/home/rocky/codebase/signal_generation_crypto", type=str)
    parser.add_argument("--params_path", default=None, type=str)
    parser.add_argument("--is_live", default=1, type=int, choices=[0, 1])
    args = parser.parse_args()

    spec = SLEEVE_SPECS[args.sleeve]
    params_path = args.params_path or spec["params_path"]
    with open(params_path) as f:
        payload = json.load(f)
    mod = load_module(os.path.join(args.sig_gen_repo, spec["utils_rel_path"]))

    build_rows, col_ls = BUILDERS[args.sleeve]
    rows = build_rows(spec, mod, payload, args.is_live)
    df = pd.DataFrame(rows, columns=col_ls).sort_values("parent_stratid").reset_index(drop=True)
    verify(df, args.sleeve, spec, payload)

    ## default index=True: dump_parentID_signalGEN_params.py reads with index_col=0.
    ## No float_format: pandas' shortest-repr floats round-trip to_csv/read_csv exactly.
    df.to_csv(args.output_file)
    print(f"wrote {len(df)} rows -> {args.output_file}")


if __name__ == "__main__":
    main()
