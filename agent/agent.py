#!/usr/bin/env python
# coding: utf-8
from dotenv import load_dotenv
load_dotenv()

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from langchain_groq import ChatGroq
from langchain.agents import initialize_agent
from langchain.tools import Tool

from monitoring.logger import log_agent_activity
from memory.episodic_memory import save_episode, search_memory

from tools.data_tools import (
    get_stuck_ros, correlate_market_pipeline, get_top_stuck_ros_summary,
    filter_sort_roster, state_pipeline_summary, compute_composite_score,
    detect_stage_duration_anomalies,
)
from tools.web_search_tool import web_search
from tools.visualization_tools import (
    plot_market_trend, plot_stuck_ro_tracker, plot_duration_anomaly,
    plot_health_heatmap, plot_retry_lift, plot_state_overview,
)
from tools.semantic_tool import explain_pipeline_term
from tools.procedural_tools import (
    triage_stuck_ros, market_health_report, retry_effectiveness_analysis,
)


# ── LLM ──────────────────────────────────────────────────────────────────────
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)


# ── Wrappers ─────────────────────────────────────────────────────────────────
def _stuck_tool(_=None):
    df = get_stuck_ros()
    return df[["RO_ID","ORG_NM","CNT_STATE","LATEST_STAGE_NM"]].head(10).to_string(index=False)

def _top_stuck_tool(n=None):
    try: n = int(str(n).strip())
    except Exception: n = 5
    return get_top_stuck_ros_summary(n)

def _filter_state_tool(state):
    df = filter_sort_roster(state)
    if df.empty: return f"No ROs found for state '{state}'."
    lines = [f"{r['RO_ID']} | {r['ORG_NM']} | {r['LATEST_STAGE_NM']}"
             for _, r in df.head(10).iterrows()]
    return "\n".join(lines)

def _state_summary_tool(_=None):
    try: return state_pipeline_summary().head(10).to_string(index=False)
    except Exception as e: return f"Error: {e}"

def _composite_tool(_=None):
    try: return compute_composite_score().head(10).to_string(index=False)
    except Exception as e: return f"Error: {e}"

def _anomaly_tool(_=None):
    result = detect_stage_duration_anomalies()
    if isinstance(result, str): return result
    return result.head(10).to_string(index=False) if not result.empty else "No anomalies."

def _correlate_tool(state): return str(correlate_market_pipeline(state))

def _plot_market_tool(state):
    if not state: state = "TX"
    if "," in state: state = state.split(",")[0].strip()
    _, msg = plot_market_trend(state)
    return msg

def _plot_stuck_tool(_=None):
    _, msg = plot_stuck_ro_tracker(); return msg

def _plot_anomaly_tool(_=None):
    _, msg = plot_duration_anomaly(); return msg

def _plot_heatmap_tool(_=None):
    _, msg = plot_health_heatmap(); return msg

def _plot_retry_tool(_=None):
    _, msg = plot_retry_lift(); return msg

def _plot_overview_tool(_=None):
    _, msg = plot_state_overview(); return msg


# ── Tool registry ─────────────────────────────────────────────────────────────
tools = [
    Tool("GetStuckRosterOperations",        _stuck_tool,        "Get top stuck ROs."),
    Tool("CorrelateMarketPipeline",          _correlate_tool,    "Pipeline + market health for a US state code."),
    Tool("GetTopStuckRosterSummary",         _top_stuck_tool,    "Summary of top N stuck ROs. Input: number N."),
    Tool("WebSearch",                        web_search,         "Search web for healthcare regulations or external context."),
    Tool("PlotMarketTrend",                  _plot_market_tool,  "Plot market SCS% trend for a state.", return_direct=True),
    Tool("PlotStuckRosterTracker",           _plot_stuck_tool,   "Visualize stuck ROs.",                 return_direct=True),
    Tool("PlotDurationAnomaly",              _plot_anomaly_tool, "Plot stage duration anomalies.",        return_direct=True),
    Tool("PlotHealthHeatmap",                _plot_heatmap_tool, "Health heatmap (org × stage).",        return_direct=True),
    Tool("PlotRetryLift",                    _plot_retry_tool,   "First-iter vs retry success chart.",   return_direct=True),
    Tool("PlotStateOverview",                _plot_overview_tool,"State overview bubble chart.",         return_direct=True),
    Tool("ExplainPipelineTerm",              explain_pipeline_term, "Explain a pipeline domain term."),
    Tool("TriageStuckRosterOperations",      triage_stuck_ros,   "Triage & prioritize stuck ROs."),
    Tool("MarketHealthReport",               market_health_report, "Health report for a state. Input: state code."),
    Tool("RetryEffectivenessAnalysis",       retry_effectiveness_analysis, "Analyze retry effectiveness."),
    Tool("FilterRosterByState",              _filter_state_tool, "List ROs for a given state code."),
    Tool("StatePipelineSummary",             _state_summary_tool,"Aggregate pipeline metrics across states."),
    Tool("ComputeCompositePipelineScore",    _composite_tool,    "Compute composite health score per RO."),
    Tool("DetectPipelineDurationAnomalies",  _anomaly_tool,      "Detect stage duration anomalies."),
]


# ── Agent ─────────────────────────────────────────────────────────────────────
PREFIX = """
You are RosterIQ — an AI healthcare operations assistant.
You diagnose provider roster pipeline issues and surface market-level insights.

Tool selection guide:
- Stuck ROs            → GetStuckRosterOperations | TriageStuckRosterOperations
- State pipeline       → FilterRosterByState | StatePipelineSummary | MarketHealthReport
- Market correlation   → CorrelateMarketPipeline
- Retry analysis       → RetryEffectivenessAnalysis
- Health score         → ComputeCompositePipelineScore
- Duration issues      → DetectPipelineDurationAnomalies | PlotDurationAnomaly
- Visualize market     → PlotMarketTrend
- Visualize stuck      → PlotStuckRosterTracker
- Health heatmap       → PlotHealthHeatmap
- Retry lift chart     → PlotRetryLift
- State overview       → PlotStateOverview
- External context     → WebSearch
- Term explanation     → ExplainPipelineTerm

Rules:
1. Do NOT call the same tool twice with the same input.
2. After a tool result, decide if more steps are needed before answering.
3. Provide a clear, concise final answer.
"""

_internal_agent = initialize_agent(
    tools=tools, llm=llm,
    agent="zero-shot-react-description",
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5,
    early_stopping_method="generate",
    agent_kwargs={"prefix": PREFIX},
)


class AgentWrapper:
    def run(self, query: str) -> str:
        past = search_memory(query)
        context = ""
        if past:
            context = "\n[Relevant past findings]\n" + "\n".join(
                f"- {m.get('query','')}: {d[:200]}" for m, d in past[:2]
            ) + "\n\n"

        try:
            resp   = _internal_agent.invoke({"input": context + query})
            result = resp.get("output","") if isinstance(resp, dict) else str(resp)
        except Exception as e:
            df     = get_stuck_ros()
            result = ("Fallback — Stuck ROs:\n\n"
                      + df[["RO_ID","ORG_NM","CNT_STATE","LATEST_STAGE_NM"]].head(10).to_string(index=False))

        save_episode(query, result)
        log_agent_activity(query, result)
        return result


agent = AgentWrapper()
