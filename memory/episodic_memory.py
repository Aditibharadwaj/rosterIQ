#!/usr/bin/env python
# coding: utf-8

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import chromadb
import datetime
from config import CHROMA_DIR

client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection("roster_memory")


def save_episode(query: str, response: str):
    """Persist a query/response pair with timestamp."""
    collection.add(
        documents=[str(response)],
        metadatas=[{"query": query, "timestamp": datetime.datetime.now().isoformat()}],
        ids=[str(datetime.datetime.now().timestamp())],
    )


def search_memory(query: str, n_results: int = 3):
    """Return relevant past episodes for a query."""
    try:
        results = collection.query(query_texts=[query], n_results=n_results)
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        return list(zip(metas, docs))
    except Exception:
        return []


def retrieve_all_history(limit: int = 50):
    """Return the most recent episodes for display."""
    try:
        result = collection.get(limit=limit, include=["documents", "metadatas"])
        docs   = result.get("documents", [])
        metas  = result.get("metadatas", [])
        return list(zip(metas, docs))
    except Exception:
        return []
