#!/usr/bin/env python3
"""
Media Pulse Dashboard — Scraper (RSS Edition)
===============================================
Directive: directives/scrape_sites.md
Purpose: Fetch latest headlines from 5 target media sites via RSS feeds.
Output: .tmp/headlines.json

Self-Anneal Note: Switched from CSS scraping to RSS feeds on 2026-02-28.
CSS selectors failed for Reuters (403), BBC, and Guardian (JS-rendered pages).
RSS feeds are purpose-built for machine access — always reliable, always structured.

Usage: python3 execution/scrape_sites.py
"""

import json
import os
from datetime import datetime, timezone

try:
    import feedparser
except ImportError:
    print("Missing dependency. Run: pip3 install feedparser")
    exit(1)

# ── RSS Feed Configuration ─────────────────────────────────────────────────────
SITES = [
    {
        "name": "Reuters",
        "rss": "https://feeds.reuters.com/reuters/topNews",
    },
    {
        "name": "BBC News",
        "rss": "http://feeds.bbci.co.uk/news/rss.xml",
    },
    {
        "name": "The Guardian",
        "rss": "https://www.theguardian.com/world/rss",
    },
    {
        "name": "AP News",
        "rss": "https://rsshub.app/apnews/topics/apf-topnews",
    },
    {
        "name": "TechCrunch",
        "rss": "https://techcrunch.com/feed/",
    },
]

MAX_HEADLINES_PER_SITE = 20


# ── Scraper ─────────────────────────────────────────────────────────────────────
def scrape_site(site: dict) -> list:
    """Fetch headlines from a site's RSS feed."""
    print(f"  → Fetching {site['name']} RSS...")
    results = []

    try:
        feed = feedparser.parse(site["rss"])

        if feed.bozo and not feed.entries:
            print(f"    ⚠️  Could not parse RSS for {site['name']}")
            return []

        for entry in feed.entries[:MAX_HEADLINES_PER_SITE]:
            headline = entry.get("title", "").strip()
            url = entry.get("link", "")
            published = entry.get("published", "")

            if headline and len(headline) > 5:
                results.append({
                    "source": site["name"],
                    "headline": headline,
                    "url": url,
                    "published": published,
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                })

        print(f"    ✅ Found {len(results)} headlines")

    except Exception as e:
        print(f"    ❌ Error fetching {site['name']}: {e}")

    return results


def main():
    print("\n🌐 Media Pulse — Headline Scraper (RSS)")
    print("=" * 40)

    all_headlines = []
    for site in SITES:
        headlines = scrape_site(site)
        all_headlines.extend(headlines)

    os.makedirs(".tmp", exist_ok=True)
    output_path = ".tmp/headlines.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_headlines, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Done! {len(all_headlines)} headlines saved to {output_path}")
    print("   Run analyze_sentiment.py next.\n")

    print("📰 Sample headlines:")
    for item in all_headlines[:5]:
        print(f"   [{item['source']}] {item['headline'][:70]}...")
    print()


if __name__ == "__main__":
    main()
