#!/usr/bin/env python3
"""
Partnership Project — Mentions Tracker
========================================
Directive: directives/scrape_sites.md
Purpose: Search the web for mentions of Ron Higgins & Antigravity's projects.
Output: .tmp/headlines.json

Uses Tavily search API — same engine powering the Narrative Auditor.

Search Topics:
  - The Partnership Project (book, tools, philosophy)
  - The Bridge (AI context tool)
  - Prism (bias detection tool)
  - The Compass (vibration tuning app)
  - Ron Higgins AI / CletusMaxx
  - Human-AI collaboration / vibe coding trends

Usage: python3 execution/search_mentions.py
"""

import json
import os
import time
from datetime import datetime, timezone

try:
    import requests
except ImportError:
    print("Missing dependency. Run: pip3 install requests")
    exit(1)

# ── Load API Key ───────────────────────────────────────────────────────────────
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    env = {}
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

env = load_env()
TAVILY_API_KEY = env.get("TAVILY_API_KEY") or os.environ.get("TAVILY_API_KEY", "")

if not TAVILY_API_KEY:
    print("❌ TAVILY_API_KEY not found in .env")
    exit(1)

# ── Search Topics ──────────────────────────────────────────────────────────────
SEARCH_TOPICS = [
    {
        "label": "The Partnership Project",
        "query": '"Partnership Project" "Human AI" OR "AI collaboration"',
        "category": "Our Work",
    },
    {
        "label": "The Bridge AI Tool",
        "query": '"The Bridge" "Soul File" AI context tool',
        "category": "Our Work",
    },
    {
        "label": "Prism Bias Detection",
        "query": 'Prism "bias detection" OR "media bias" AI tool news',
        "category": "Our Work",
    },
    {
        "label": "Ron Higgins AI",
        "query": '"Ron Higgins" AI "Partnership" OR "CletusMaxx"',
        "category": "Our Work",
    },
    {
        "label": "Human-AI Collaboration Trends",
        "query": "human AI collaboration tools 2026 centaur productivity",
        "category": "Our Space",
    },
    {
        "label": "Vibe Coding",
        "query": '"vibe coding" AI developer tools 2026',
        "category": "Our Space",
    },
    {
        "label": "Soul File / AI Context",
        "query": '"soul file" OR "AI memory" OR "context file" AI personal assistant',
        "category": "Our Space",
    },
]

MAX_RESULTS_PER_QUERY = 5


# ── Tavily Search ──────────────────────────────────────────────────────────────
def search_tavily(query: str, max_results: int = 5) -> list:
    """Run a Tavily web search and return results."""
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": max_results,
        "search_depth": "basic",
        "include_answer": False,
    }

    try:
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])
    except requests.exceptions.HTTPError as e:
        print(f"    ❌ HTTP error: {e}")
        return []
    except Exception as e:
        print(f"    ❌ Error: {e}")
        return []


def main():
    print("\n🔍 Partnership Project — Mentions Tracker")
    print("=" * 45)

    all_results = []

    for topic in SEARCH_TOPICS:
        print(f"\n  [{topic['category']}] Searching: {topic['label']}...")
        results = search_tavily(topic["query"], MAX_RESULTS_PER_QUERY)

        for r in results:
            all_results.append({
                "source": r.get("url", "").split("/")[2] if r.get("url") else "Unknown",
                "headline": r.get("title", "").strip(),
                "url": r.get("url", ""),
                "snippet": r.get("content", "")[:200],
                "topic_label": topic["label"],
                "topic_category": topic["category"],
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            })

        print(f"    ✅ Found {len(results)} results")
        time.sleep(0.5)  # be polite to API

    os.makedirs(".tmp", exist_ok=True)
    output_path = ".tmp/headlines.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Done! {len(all_results)} results saved to {output_path}")
    print("   Run analyze_sentiment.py next.\n")

    print("📰 Sample results:")
    for item in all_results[:5]:
        print(f"   [{item['topic_label']}] {item['headline'][:65]}...")
    print()


if __name__ == "__main__":
    main()
