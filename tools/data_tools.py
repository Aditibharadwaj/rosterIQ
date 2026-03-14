#!/usr/bin/env python
# coding: utf-8

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pandas as pd
from config import ROSTER_DATA_PATH, MARKET_DATA_PATH

roster_df = pd.read_csv(ROSTER_DATA_PATH)
market_df = pd.read_csv(MARKET_DATA_PATH)


def get_stuck_ros():
    return roster_df[roster_df["IS_STUCK"] == 1].copy()


def get_failed_ros():
    return roster_df[roster_df["IS_FAILED"] == 1].copy()


def filter_by_state(state: str):
    return roster_df[roster_df["CNT_STATE"].str.upper() == state.upper().strip()].copy()


def correlate_market_pipeline(state: str) -> dict:
    state = state.upper().strip()
    pipeline = roster_df[roster_df["CNT_STATE"].str.upper() == state]
    market   = market_df[market_df["MARKET"].str.upper() == state]
    success_rate = float(market["SCS_PERCENT"].mean()) if not market.empty else None
    return {
        "state": state,
        "total_ro": int(len(pipeline)),
        "stuck_ros": int(pipeline["IS_STUCK"].sum()),
        "failed_ros": int(pipeline["IS_FAILED"].sum()),
        "market_success_rate": success_rate,
    }


def get_top_stuck_ros_summary(n=5) -> str:
    try:
        n = int(str(n).strip())
    except Exception:
        n = 5
    df = get_stuck_ros()
    if df.empty:
        return "No stuck roster operations found."
    rows = df.reset_index(drop=True).iloc[: min(n, len(df))]
    lines = [
        f"RO_ID: {r['RO_ID']} | Org: {r['ORG_NM']} | State: {r['CNT_STATE']} | Stage: {r['LATEST_STAGE_NM']}"
        for _, r in rows.iterrows()
    ]
    return "\n".join(lines)


def filter_sort_roster(state=None, stage=None, sort_by=None, ascending=True, limit=20):
    df = roster_df.copy()
    if state:
        df = df[df["CNT_STATE"].str.upper() == str(state).upper().strip()]
    if stage:
        df = df[df["LATEST_STAGE_NM"].str.upper() == str(stage).upper().strip()]
    if sort_by and sort_by in df.columns:
        df = df.sort_values(by=sort_by, ascending=ascending)
    return df.head(limit)


def state_pipeline_summary():
    return (
        roster_df.groupby("CNT_STATE")
        .agg(total_ro=("RO_ID","count"), stuck_ros=("IS_STUCK","sum"), failed_ros=("IS_FAILED","sum"))
        .reset_index()
    )


def compute_composite_score():
    df = roster_df.copy()
    df["pipeline_health_score"] = (1 - df["IS_STUCK"]) * 0.4 + (1 - df["IS_FAILED"]) * 0.4
    return df[["RO_ID","CNT_STATE","pipeline_health_score"]]


def detect_stage_duration_anomalies(multiplier: float = 2.0):
    duration_columns = [c for c in roster_df.columns if "DURATION" in c.upper()]
    if not duration_columns:
        return "No duration columns detected."
    df = roster_df.copy()
    anomalies = []
    for col in duration_columns:
        col_data = pd.to_numeric(df[col], errors="coerce")
        avg = col_data.mean()
        if pd.isna(avg) or avg == 0:
            continue
        threshold = avg * multiplier
        for _, row in df[col_data > threshold].iterrows():
            anomalies.append({
                "RO_ID": row["RO_ID"],
                "stage": col,
                "duration": row[col],
                "avg": round(avg, 2),
                "threshold": round(threshold, 2),
            })
    if not anomalies:
        return "No anomalies detected."
    return pd.DataFrame(anomalies)


def retry_lift_rate():
    if "RUN_NO" not in roster_df.columns:
        return "RUN_NO column not present."
    df = (
        roster_df.groupby("CNT_STATE")
        .agg(retries=("RUN_NO", lambda x: (x > 1).sum()), failures=("IS_FAILED","sum"))
        .reset_index()
    )
    df["retry_lift_rate"] = df["retries"] / (df["failures"] + 1)
    return df


def market_trend_delta():
    if "MONTH" not in market_df.columns:
        return "MONTH column not available."
    df = market_df.sort_values(["MARKET","MONTH"]).copy()
    df["trend_delta"] = df.groupby("MARKET")["SCS_PERCENT"].diff()
    return df[["MARKET","MONTH","SCS_PERCENT","trend_delta"]]
