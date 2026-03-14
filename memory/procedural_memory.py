#!/usr/bin/env python
# coding: utf-8

PROCEDURES = {
    "triage_stuck_ros": {
        "description": "Find stuck ROs and rank by severity",
        "steps": [
            "filter IS_STUCK = True",
            "extract org, state, stage",
            "prioritize later pipeline stages",
        ],
    },
    "market_health_report": {
        "description": "Correlate pipeline health with market SCS_PERCENT",
        "steps": [
            "count stuck ROs",
            "count failed ROs",
            "retrieve market SCS_PERCENT",
            "produce summary",
        ],
    },
    "retry_effectiveness_analysis": {
        "description": "Evaluate whether retries (RUN_NO > 1) are recovering transactions",
        "steps": [
            "filter RUN_NO > 1",
            "count retry attempts vs total failures",
            "compute retry coverage rate",
        ],
    },
    "duration_anomaly_scan": {
        "description": "Flag pipeline stages with duration > 2× historical average",
        "steps": [
            "compute mean per duration column",
            "flag rows exceeding 2× mean",
            "return anomaly report",
        ],
    },
}


def get_procedure(name: str):
    return PROCEDURES.get(name, "Procedure not found.")


def update_procedure(name: str, description: str = None, steps: list = None):
    if name not in PROCEDURES:
        PROCEDURES[name] = {"description": "", "steps": []}
    if description:
        PROCEDURES[name]["description"] = description
    if steps:
        PROCEDURES[name]["steps"] = steps
    return f"Procedure '{name}' updated."


def list_procedures():
    return {k: v["description"] for k, v in PROCEDURES.items()}
