#!/usr/bin/env python
# coding: utf-8

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime
from config import LOG_FILE


def log_agent_activity(query: str, response: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = (
        f"\n{'='*50}\n"
        f"Time: {timestamp}\n\n"
        f"Query:\n{query}\n\n"
        f"Response:\n{response}\n"
        f"{'='*50}\n"
    )
    with open(LOG_FILE, "a") as f:
        f.write(entry)
