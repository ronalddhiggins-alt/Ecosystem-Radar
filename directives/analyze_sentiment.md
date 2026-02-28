# Directive: Analyze Sentiment
## Goal
Score each headline from the scraped headlines JSON using Gemini API.
Produce a sentiment score (-1.0 to +1.0) and topic tags for each headline.

## Inputs
- `.tmp/headlines.json` (produced by `scrape_sites.py`)
- `GEMINI_API_KEY` from `.env`

## Tool
`execution/analyze_sentiment.py`

## Output
`.tmp/analysis.json` — same structure as headlines.json with added fields:
```json
[
  {
    "source": "Reuters",
    "headline": "...",
    "url": "...",
    "fetched_at": "...",
    "sentiment_score": 0.3,
    "sentiment_label": "Positive",
    "topics": ["AI", "Technology"]
  }
]
```

## Sentiment Scale
- **-1.0 to -0.3**: Negative (fear, alarm, crisis framing)
- **-0.3 to +0.3**: Neutral / Factual
- **+0.3 to +1.0**: Positive (optimism, success, solution framing)

## Gemini Prompt Template
```
Analyze this news headline for sentiment and topic.
Return JSON only: {"score": float between -1 and 1, "label": "Positive/Neutral/Negative", "topics": [list of 1-3 topic strings]}
Headline: "{headline}"
```

## Edge Cases
- If Gemini rate-limits: add 0.5s delay between requests, batch in groups of 10
- If response is not valid JSON: log headline, assign score 0.0 (neutral), continue

## Known Issues
*(Update as discovered)*
