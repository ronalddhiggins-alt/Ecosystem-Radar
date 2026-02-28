import { useState, useEffect } from 'react'
import {
    RadarChart, Radar, PolarGrid, PolarAngleAxis,
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts'
import './App.css'

// ── Data Loader ───────────────────────────────────────────────────────────────
// In production this fetches from /analysis.json (in public/).
// For dev with no server, we inline a snapshot (updated by running the Python pipeline).
const loadData = async () => {
    try {
        const res = await fetch('/analysis.json')
        if (!res.ok) throw new Error('Not found')
        return await res.json()
    } catch {
        return []
    }
}

// ── Helpers ───────────────────────────────────────────────────────────────────
const sentimentColor = (score) => {
    if (score > 0.2) return '#22c55e'
    if (score < -0.2) return '#ef4444'
    return '#f59e0b'
}

const sentimentEmoji = (label) => {
    if (label === 'Positive') return '🟢'
    if (label === 'Negative') return '🔴'
    return '🟡'
}

const groupByTopic = (data) => {
    const map = {}
    data.forEach(item => {
        const t = item.topic_label
        if (!map[t]) map[t] = { label: t, count: 0, totalScore: 0 }
        map[t].count++
        map[t].totalScore += item.sentiment_score
    })
    return Object.values(map).map(g => ({
        topic: g.label.replace(' AI Tool', '').replace(' Trends', ''),
        avg: parseFloat((g.totalScore / g.count).toFixed(2)),
        count: g.count,
    }))
}

// ── Components ────────────────────────────────────────────────────────────────
function StatCard({ emoji, value, label }) {
    return (
        <div className="stat-card">
            <div className="stat-emoji">{emoji}</div>
            <div className="stat-value">{value}</div>
            <div className="stat-label">{label}</div>
        </div>
    )
}

function SentimentBar({ data }) {
    return (
        <div className="chart-card">
            <h3 className="chart-title">📡 Topic Sentiment Radar</h3>
            <p className="chart-sub">Average sentiment score per tracked topic (−1 negative → +1 positive)</p>
            <ResponsiveContainer width="100%" height={260}>
                <BarChart data={data} layout="vertical" margin={{ left: 10, right: 30, top: 10, bottom: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis type="number" domain={[-1, 1]} tickCount={5} tick={{ fill: '#8b96b0', fontSize: 11 }} />
                    <YAxis type="category" dataKey="topic" width={130} tick={{ fill: '#f0f4ff', fontSize: 11 }} />
                    <Tooltip
                        contentStyle={{ background: '#0f1829', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8 }}
                        labelStyle={{ color: '#f0f4ff' }}
                        formatter={(v) => [v.toFixed(2), 'Sentiment']}
                    />
                    <Bar dataKey="avg" radius={[0, 4, 4, 0]}>
                        {data.map((entry, i) => (
                            <Cell key={i} fill={sentimentColor(entry.avg)} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    )
}

function MentionsFeed({ data, filter, setFilter }) {
    const topics = ['All', ...new Set(data.map(d => d.topic_label))]
    const filtered = filter === 'All' ? data : data.filter(d => d.topic_label === filter)

    return (
        <div className="chart-card feed-card">
            <h3 className="chart-title">📰 Mentions Feed</h3>
            <div className="filter-row">
                {topics.map(t => (
                    <button
                        key={t}
                        className={`filter-btn ${filter === t ? 'active' : ''}`}
                        onClick={() => setFilter(t)}
                    >
                        {t.replace(' AI Tool', '').replace(' Trends', '')}
                    </button>
                ))}
            </div>
            <div className="feed-list">
                {filtered.map((item, i) => (
                    <a
                        key={i}
                        href={item.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="feed-item"
                    >
                        <span className="feed-emoji">{sentimentEmoji(item.sentiment_label)}</span>
                        <div className="feed-content">
                            <div className="feed-headline">{item.headline}</div>
                            <div className="feed-meta">
                                <span className="feed-source">{item.source}</span>
                                <span className="feed-topic">{item.topic_label}</span>
                            </div>
                        </div>
                    </a>
                ))}
            </div>
        </div>
    )
}

// ── Main App ──────────────────────────────────────────────────────────────────
export default function App() {
    const [data, setData] = useState([])
    const [loading, setLoading] = useState(true)
    const [filter, setFilter] = useState('All')
    const [lastUpdated, setLastUpdated] = useState('')

    useEffect(() => {
        loadData().then(d => {
            setData(d)
            setLoading(false)
            if (d.length > 0) {
                const date = new Date(d[0].fetched_at)
                setLastUpdated(date.toLocaleString())
            }
        })
    }, [])

    const topicData = groupByTopic(data)
    const positive = data.filter(d => d.sentiment_score > 0.2).length
    const neutral = data.filter(d => d.sentiment_score >= -0.2 && d.sentiment_score <= 0.2).length
    const negative = data.filter(d => d.sentiment_score < -0.2).length

    return (
        <div className="app">
            {/* Header */}
            <header className="header">
                <div className="header-left">
                    <div className="logo">📡</div>
                    <div>
                        <h1 className="title">Ecosystem Radar</h1>
                        <p className="subtitle">The Partnership Project — Mission Intelligence</p>
                    </div>
                </div>
                <div className="header-right">
                    {lastUpdated && <span className="last-updated">Last scan: {lastUpdated}</span>}
                    <div className="refresh-hint">Run <code>python3 execution/search_mentions.py</code> to refresh</div>
                </div>
            </header>

            {/* Mission Statement */}
            <div className="mission-bar">
                🌉 Tracking the world's conversation around Human-AI collaboration, vibe coding, and The Partnership Project.
            </div>

            {loading ? (
                <div className="loading">
                    <div className="loading-spinner" />
                    <p>Loading radar data…</p>
                    <p className="loading-hint">Run <code>python3 execution/search_mentions.py && python3 execution/analyze_sentiment.py</code> first</p>
                </div>
            ) : data.length === 0 ? (
                <div className="empty">
                    <p>📭 No data found. Run the pipeline first:</p>
                    <code>python3 execution/search_mentions.py && python3 execution/analyze_sentiment.py</code>
                </div>
            ) : (
                <>
                    {/* Stats */}
                    <div className="stats-row">
                        <StatCard emoji="🔍" value={data.length} label="Mentions Found" />
                        <StatCard emoji="🟢" value={positive} label="Positive" />
                        <StatCard emoji="🟡" value={neutral} label="Neutral" />
                        <StatCard emoji="🔴" value={negative} label="Negative" />
                        <StatCard emoji="📂" value={topicData.length} label="Topics Tracked" />
                    </div>

                    {/* Charts */}
                    <div className="charts-row">
                        <SentimentBar data={topicData} />
                    </div>

                    {/* Feed */}
                    <MentionsFeed data={data} filter={filter} setFilter={setFilter} />
                </>
            )}

            <footer className="footer">
                Built by Ron Higgins & Antigravity • The Partnership Project 🌉 • Creative Commons
            </footer>
        </div>
    )
}
