#!/usr/bin/env python
# coding: utf-8

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR        = os.path.join(BASE_DIR, "data")
ROSTER_DATA_PATH = os.path.join(DATA_DIR, "roster_processing_details.csv")
MARKET_DATA_PATH = os.path.join(DATA_DIR, "aggregated_operational_metrics.csv")

PROCEDURE_PATH  = os.path.join(BASE_DIR, "procedures", "diagnostic_procedures.json")
KNOWLEDGE_PATH  = os.path.join(BASE_DIR, "knowledge", "pipeline_knowledge.json")
CHROMA_DIR      = os.path.join(BASE_DIR, "chroma_store")
LOG_FILE        = os.path.join(BASE_DIR, "agent_activity.log")
