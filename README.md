# 📡 Ecosystem Radar

**The Partnership Project — Mission Intelligence Dashboard**

A live dashboard that scans the web for what people are saying about Human-AI collaboration, vibe coding, Soul Files, and The Partnership Project space.

## Live URL
🌐 **[ecosystem-radar-three.vercel.app](https://ecosystem-radar-three.vercel.app)**

## What It Does
- 🔍 Searches 7 topic categories using Tavily web search
- 🧠 Scores headline sentiment (positive / neutral / negative)
- 📊 Visualizes results in an interactive dashboard
- 📰 Filterable mentions feed — click any result to read the full article

## How to Refresh Data
```bash
python3 execution/search_mentions.py     # fetch fresh mentions
python3 execution/analyze_sentiment.py   # score sentiment
cp .tmp/analysis.json public/analysis.json  # update dashboard data
```

Then push to GitHub → Vercel auto-redeploys.

## Project Structure
```
media_dashboard/
├── directives/          # SOPs (scrape_sites.md, analyze_sentiment.md)
├── execution/           # Python scripts (search_mentions.py, analyze_sentiment.py)
├── src/                 # React frontend (App.jsx, App.css)
├── public/              # Static assets incl. analysis.json
└── .env                 # API keys (not committed)
```

## Tech Stack
- **Search**: Tavily API
- **Analysis**: Keyword-based sentiment scoring (deterministic, no API cost)
- **Frontend**: React + Recharts + Vite
- **Hosting**: Vercel

## Built By
Ron Higgins & Antigravity — The Partnership Project 🌉  
Creative Commons License
