#!/usr/bin/env python
# coding: utf-8

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from memory.procedural_memory import get_procedure
from tools.data_tools import get_stuck_ros, correlate_market_pipeline, get_failed_ros


def triage_stuck_ros(_=None) -> str:
    procedure = get_procedure("triage_stuck_ros")
    df = get_stuck_ros()
    if df is None or df.empty:
        return "No stuck roster operations found."
    df = df.reset_index(drop=True)
    result = df[["RO_ID","ORG_NM","CNT_STATE","LATEST_STAGE_NM"]].head(10)
    return (
        f"{'='*50}\nTriage: Stuck Roster Operations (Top 10)\n"
        f"Procedure: {procedure.get('description','')}\n{'='*50}\n\n"
        + result.to_string(index=False)
        + "\n\nRecommendation: Investigate the stage each RO is stuck in and review processing logs."
    )


def market_health_report(state: str) -> str:
    r = correlate_market_pipeline(state)
    total, stuck, failed = r["total_ro"], r["stuck_ros"], r["failed_ros"]
    if total == 0:
        return f"No roster operations found for market '{state}'."
    successful   = max(total - stuck - failed, 0)
    health_score = (successful / total) * 100
    market_str   = f"{r['market_success_rate']:.2f}%" if r["market_success_rate"] else "N/A"
    if health_score > 95:
        insight = "Pipeline performance is healthy."
    elif health_score > 85:
        insight = "Moderate performance — some investigation recommended."
    else:
        insight = "Degraded pipeline health — immediate investigation required."
    return (
        f"\nPipeline Health Report — {state}\n{'='*40}\n"
        f"Total ROs       : {total}\n"
        f"Successful      : {successful}\n"
        f"Failed          : {failed}\n"
        f"Stuck           : {stuck}\n"
        f"Health Score    : {health_score:.2f}%\n"
        f"Market SCS      : {market_str}\n\n"
        f"Insight: {insight}\n"
    )


def retry_effectiveness_analysis(_=None) -> str:
    df = get_failed_ros()
    if df is None or df.empty:
        return "No failed roster operations found."
    if "RUN_NO" not in df.columns:
        return "RUN_NO column not found — cannot determine retry attempts."
    retry_df      = df[df["RUN_NO"] > 1]
    total_failed  = len(df)
    retry_count   = len(retry_df)
    if retry_count == 0:
        return (f"Total Failed: {total_failed}\nRetry Attempts: 0\n\n"
                "Failures are not being retried. Enable automated retry logic.")
    rate = (retry_count / total_failed) * 100
    insight = ("Retry mechanism effective." if rate > 70
               else "Partial effectiveness — needs improvement." if rate > 40
               else "Underperforming — most failures not retried.")
    return (
        f"Total Failed    : {total_failed}\n"
        f"Retry Attempts  : {retry_count}\n"
        f"Retry Coverage  : {rate:.2f}%\n\n"
        f"Insight: {insight}"
    )
