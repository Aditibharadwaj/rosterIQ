#!/usr/bin/env python
# coding: utf-8

import os

_client = None


def _get_client():
    global _client
    if _client is None:
        key = os.getenv("TAVILY_API_KEY")
        if not key:
            raise EnvironmentError("TAVILY_API_KEY not set in environment.")
        try:
            from tavily import TavilyClient
        except ImportError:
            raise ImportError("tavily-python is not installed. Run: pip install tavily-python")
        _client = TavilyClient(api_key=key)
    return _client


def web_search(query: str) -> str:
    if not query or not query.strip():
        return "No search query provided."
    try:
        client  = _get_client()
        resp    = client.search(query=query, search_depth="basic", max_results=5)
        results = resp.get("results", [])
        if not results:
            return "No web results found."
        lines = ["**Web Search Results:**\n"]
        for r in results:
            lines.append(
                f"**{r.get('title','')}**\n"
                f"{r.get('content','')}\n"
                f"Source: {r.get('url','')}\n"
            )
        return "\n".join(lines)
    except EnvironmentError as e:
        return f"Web search config error: {e}"
    except Exception as e:
        return f"Web search failed: {e}"
