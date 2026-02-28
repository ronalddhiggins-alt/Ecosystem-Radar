#!/usr/bin/env python3
"""
Partnership Project — Sentiment Analyzer (Keyword-Based)
=========================================================
Directive: directives/analyze_sentiment.md
Purpose: Score each result using keyword matching (zero API cost).
Input:  .tmp/headlines.json
Output: .tmp/analysis.json

Self-Anneal Notes:
  - 2026-02-28: Switched from google.generativeai to google.genai
  - 2026-02-28: Switched from Gemini API to keyword-based analysis.
    Reason: Free tier quota exhausted. Keyword scoring is deterministic,
    reliable, zero cost, and instantly executable — better for batch pipeline.

Usage: python3 execution/analyze_sentiment.py
"""

import json
import os
from datetime import datetime, timezone

# ── Keyword Dictionaries ───────────────────────────────────────────────────────
POSITIVE_WORDS = {
    "innovation", "breakthrough", "success", "launch", "partnership", "new",
    "progress", "collaboration", "opportunity", "growth", "improve", "advance",
    "benefit", "achieve", "thrive", "empower", "transform", "unlock", "enable",
    "creative", "future", "hope", "pioneer", "lead", "integrate", "build",
    "connect", "develop", "research", "discover", "solution", "award", "milestone"
}

NEGATIVE_WORDS = {
    "crisis", "threat", "warning", "attack", "fail", "collapse", "danger",
    "loss", "conflict", "war", "strike", "kill", "death", "fear", "risk",
    "concern", "problem", "issue", "ban", "defect", "hack", "breach", "scam",
    "bias", "discrimination", "reject", "block", "cut", "shortage", "alarm",
    "controversial", "scandal", "fraud", "leak", "exploit"
}

# Topic keyword mapping
TOPIC_KEYWORDS = {
    "AI Collaboration": ["collaboration", "partnership", "human-ai", "centaur", "together"],
    "AI Tools": ["tool", "app", "software", "platform", "product", "launch"],
    "Technology": ["tech", "technology", "digital", "system", "data", "model"],
    "Music": ["music", "song", "audio", "sound", "creative", "artist"],
    "Media": ["media", "news", "publish", "article", "report", "journalism"],
    "Healthcare": ["health", "medical", "patient", "doctor", "hospital"],
    "Business": ["business", "corporate", "company", "market", "industry"],
    "Policy": ["policy", "regulation", "government", "law", "rule"],
    "Research": ["research", "study", "paper", "academic", "science"],
}

# Which topics count as high relevance to our mission
HIGH_RELEVANCE_TOPICS = {"AI Collaboration", "AI Tools"}


def detect_topics(headline: str) -> list:
    h = headline.lower()
    return [topic for topic, keywords in TOPIC_KEYWORDS.items()
            if any(kw in h for kw in keywords)][:3] or ["General"]


def score_headline(headline: str) -> dict:
    """Score a headline using keyword matching."""
    words = set(headline.lower().split())
    pos_count = len(words & POSITIVE_WORDS)
    neg_count = len(words & NEGATIVE_WORDS)

    if pos_count == neg_count == 0:
        score = 0.0
        label = "Neutral"
    else:
        total = pos_count + neg_count
        score = round((pos_count - neg_count) / total, 2)
        if score > 0.2:
            label = "Positive"
        elif score < -0.2:
            label = "Negative"
        else:
            label = "Neutral"

    topics = detect_topics(headline)
    relevance = "High" if any(t in HIGH_RELEVANCE_TOPICS for t in topics) else "Medium"

    return {
        "sentiment_score": score,
        "sentiment_label": label,
        "topics": topics,
        "relevance": relevance,
    }


def main():
    print("\n🧠 Partnership Tracker — Keyword Sentiment Analyzer")
    print("=" * 50)

    input_path = ".tmp/headlines.json"
    if not os.path.exists(input_path):
        print(f"❌ {input_path} not found. Run search_mentions.py first.")
        exit(1)

    with open(input_path, encoding="utf-8") as f:
        headlines = json.load(f)

    print(f"   Analyzing {len(headlines)} results (keyword-based, no API)...\n")

    analyzed = []
    for item in headlines:
        sentiment = score_headline(item["headline"])
        analyzed.append({**item, **sentiment})
        print(f"   {sentiment['sentiment_label']:8} | {item['headline'][:55]}...")

    os.makedirs(".tmp", exist_ok=True)
    output_path = ".tmp/analysis.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(analyzed, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Done! {len(analyzed)} results saved to {output_path}")

    # Summary by topic_label
    by_topic = {}
    for item in analyzed:
        t = item["topic_label"]
        if t not in by_topic:
            by_topic[t] = []
        by_topic[t].append(item["sentiment_score"])

    print("\n📊 Average Sentiment by Topic:")
    for topic, scores in by_topic.items():
        avg = sum(scores) / len(scores)
        bar = "🟢" if avg > 0.1 else "🔴" if avg < -0.1 else "🟡"
        print(f"   {bar} {topic}: {avg:+.2f}")
    print()


if __name__ == "__main__":
    main()
