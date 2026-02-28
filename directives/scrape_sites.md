# Directive: Scrape Media Sites
## Goal
Fetch the latest headlines, timestamps, and URLs from 5 target media sites.

## Inputs
- List of target sites and their CSS selectors (defined below)
- Number of headlines to fetch per site (default: 20)

## Tool
`execution/scrape_sites.py`

## Target Sites & Selectors
| Site | URL | Headline Selector |
| :--- | :--- | :--- |
| Reuters | https://www.reuters.com | `article h3` |
| BBC News | https://www.bbc.com/news | `h3[data-testid]` |
| Fox News | https://www.foxnews.com | `h3.title a` |
| The Guardian | https://www.theguardian.com/us | `h3 a` |
| TechCrunch | https://techcrunch.com | `h2.wp-block-post-title a` |

## Output
`.tmp/headlines.json` — array of objects:
```json
[
  {
    "source": "Reuters",
    "headline": "...",
    "url": "...",
    "fetched_at": "2026-02-28T07:00:00Z"
  }
]
```

## Edge Cases
- If a site blocks requests: add `User-Agent` header (see script)
- If selector returns 0 results: log warning, continue to next site
- Rate limiting: add 1-2 second delay between site requests

## Known Issues
*(Update this section as you discover API limits, timing issues, etc.)*
