#!/usr/bin/env python
# coding: utf-8

import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import KNOWLEDGE_PATH

with open(KNOWLEDGE_PATH) as f:
    knowledge = json.load(f)


def explain_term(term: str) -> str:
    t = term.strip().upper()
    if t in knowledge:
        return f"{t}: {knowledge[t]}"
    for key in knowledge:
        if key.upper() == t:
            return f"{key}: {knowledge[key]}"
    return "Term not found in pipeline knowledge base."


def get_all_terms():
    return list(knowledge.keys())
