#!/usr/bin/env python
# coding: utf-8
"""
All plot functions return a Plotly Figure object.
Call fig.show() in CLI mode or pass to st.plotly_chart() in Streamlit.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from config import MARKET_DATA_PATH, ROSTER_DATA_PATH

market_df = pd.read_csv(MARKET_DATA_PATH)
roster_df = pd.read_csv(ROSTER_DATA_PATH)

_TEMPLATE = "plotly_dark"
_PRIMARY  = "#00D4FF"
_DANGER   = "#FF4B6E"
_WARN     = "#FFB800"
_SUCCESS  = "#00E096"


def plot_market_trend(market: str):
    market = str(market).strip().upper()
    df = market_df[market_df["MARKET"].str.upper() == market]
    if df.empty:
        return None, f"No market data found for '{market}'."

    fig = px.line(
        df, x="MONTH", y="SCS_PERCENT",
        title=f"{market} — Transaction Success Rate Trend",
        markers=True, template=_TEMPLATE,
        color_discrete_sequence=[_PRIMARY],
    )
    fig.add_hline(y=95, line_dash="dash", line_color=_DANGER,
                  annotation_text="95% Threshold", annotation_position="top left")
    fig.update_layout(xaxis_title="Month", yaxis_title="Success Rate (%)",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, f"Market trend chart rendered for '{market}'."


def plot_stuck_ro_tracker():
    df = roster_df[roster_df["IS_STUCK"] == 1].copy()
    if df.empty:
        return None, "No stuck ROs found."
    df = df.reset_index(drop=True).head(25)
    df["RANK"] = range(1, len(df) + 1)

    fig = px.bar(
        df, x="RANK", y="RO_ID", orientation="h",
        title="Stuck Roster Operations Tracker",
        hover_data=["ORG_NM", "CNT_STATE", "LATEST_STAGE_NM"],
        color="LATEST_STAGE_NM", template=_TEMPLATE,
    )
    fig.update_layout(xaxis_title="Rank", yaxis_title="RO ID",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, "Stuck RO tracker rendered."


def plot_duration_anomaly():
    df = roster_df.copy()
    actual_stages = [
        "PRE_PROCESSING_DURATION", "MAPPING_APROVAL_DURATION",
        "ISF_GEN_DURATION", "DART_GEN_DURATION",
        "DART_REVIEW_DURATION", "DART_UI_VALIDATION_DURATION", "SPS_LOAD_DURATION",
    ]
    records = []
    for col in actual_stages:
        if col not in df.columns:
            continue
        label    = col.replace("_DURATION","").replace("_"," ").title()
        actual   = pd.to_numeric(df[col], errors="coerce").mean()
        avg_col  = "AVG_" + col
        hist     = pd.to_numeric(df[avg_col], errors="coerce").mean() if avg_col in df.columns else 0
        records.append({"Stage": label, "Actual Avg": round(actual or 0, 2),
                         "Historical Avg": round(hist or 0, 2)})

    plot_df = pd.DataFrame(records).melt(id_vars="Stage", var_name="Type", value_name="Minutes")
    fig = px.bar(plot_df, x="Stage", y="Minutes", color="Type", barmode="group",
                 title="Pipeline Stage Duration: Actual vs Historical Average",
                 template=_TEMPLATE,
                 color_discrete_map={"Actual Avg": _WARN, "Historical Avg": _PRIMARY})
    fig.update_layout(xaxis_title="Stage", yaxis_title="Duration (min)",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, "Duration anomaly chart rendered."


def plot_health_heatmap():
    health_cols = [c for c in roster_df.columns if c.endswith("_HEALTH")]
    if not health_cols:
        return None, "No health flag columns found."

    cmap = {"Green": 0, "Yellow": 1, "Red": 2}
    df = roster_df[["ORG_NM"] + health_cols].copy().head(30)
    for col in health_cols:
        df[col] = df[col].map(cmap).fillna(-1)
    df = df.set_index("ORG_NM")

    fig = go.Figure(data=go.Heatmap(
        z=df.values,
        x=[c.replace("_HEALTH","").replace("_"," ").title() for c in health_cols],
        y=df.index.tolist(),
        colorscale=[[0,"#00E096"],[0.5,"#FFB800"],[1,"#FF4B6E"]],
        colorbar=dict(tickvals=[0,1,2], ticktext=["Green","Yellow","Red"]),
    ))
    fig.update_layout(title="Pipeline Stage Health Heatmap (Org × Stage)",
                      template=_TEMPLATE, xaxis_title="Stage", yaxis_title="Organization",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, "Health heatmap rendered."


def plot_retry_lift():
    if "FIRST_ITER_SCS_CNT" not in market_df.columns:
        return None, "Required columns not found."
    agg = (market_df.groupby("MARKET")[["FIRST_ITER_SCS_CNT","NEXT_ITER_SCS_CNT"]]
           .sum().reset_index())
    melted = agg.melt(id_vars="MARKET", var_name="Iteration", value_name="Success Count")
    fig = px.bar(melted, x="MARKET", y="Success Count", color="Iteration",
                 barmode="group", title="Retry Lift: First-Iteration vs Post-Retry Success",
                 template=_TEMPLATE,
                 color_discrete_map={"FIRST_ITER_SCS_CNT": _PRIMARY, "NEXT_ITER_SCS_CNT": _SUCCESS})
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, "Retry lift chart rendered."


def plot_state_overview():
    """Bubble chart: states sized by total ROs, colored by failure rate."""
    from tools.data_tools import state_pipeline_summary
    df = state_pipeline_summary()
    df["failure_rate"] = df["failed_ros"] / (df["total_ro"] + 1) * 100

    fig = px.scatter(df, x="total_ro", y="failure_rate", size="total_ro",
                     color="failure_rate", hover_name="CNT_STATE", text="CNT_STATE",
                     title="State Overview: RO Volume vs Failure Rate",
                     template=_TEMPLATE,
                     color_continuous_scale=[[0, _SUCCESS],[0.5, _WARN],[1, _DANGER]])
    fig.update_layout(xaxis_title="Total ROs", yaxis_title="Failure Rate (%)",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig, "State overview chart rendered."
