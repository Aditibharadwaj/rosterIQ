#!/usr/bin/env python
# coding: utf-8

import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import KNOWLEDGE_PATH

with open(KNOWLEDGE_PATH, "r") as f:
    knowledge = json.load(f)


def explain_pipeline_term(term: str) -> str:
    t = term.strip().lower()
    for key in knowledge:
        if key.lower() == t:
            return f"{key}: {knowledge[key]}"
    for key in knowledge:
        if key.lower() in t:
            return f"{key}: {knowledge[key]}"
    # Soft fallback
    return f"Term '{term}' not found. Available terms: {', '.join(list(knowledge.keys())[:10])} ..."
