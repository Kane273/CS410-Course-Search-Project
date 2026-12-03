import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

function highlight(text, query) {
    const terms = new Set(
        query.toLowerCase().match(/[\p{L}\p{N}_]+/gu) || []
    )

    return text.split(/([\p{L}\p{N}_]+)/gu).map((part, index) =>
        terms.has(part.toLowerCase())
            ? <mark key={index}>{part}</mark>
            : part
    )
}

function preview(text, limit = 250) {
    if (text.length <= limit) return text

    const end = text.lastIndexOf(' ', limit)

    return text.slice(0, end > 0 ? end : limit).trimEnd() + '...'
}

function App() {
    const [query, setQuery] = useState('')
    const [method, setMethod] = useState('bm25')
    const [results, setResults] = useState([])
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const [elapsed, setElapsed] = useState(null)
    const [submittedQuery, setSubmittedQuery] = useState('')

    async function search(event) {
        event.preventDefault()

        if (!query.trim() || loading) return

        setError('')
        setResults([])
        setElapsed(null)
        setLoading(true)
        setSubmittedQuery(query.trim())

        const start = performance.now()
        const params = new URLSearchParams({
            q: query.trim(),
            method
        })

        try {
            const response = await fetch(`/search?${params}`)
            if (!response.ok) throw new Error()

            const data = await response.json()

            setResults(data)
            setElapsed(performance.now() - start)
        } catch {
            setError('Search failed. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    return (
        <main>
            <h1>CS410 Course Search</h1>

            <form onSubmit={search}>
                <input
                    value={query}
                    onChange={e => setQuery(e.target.value)}
                    placeholder="Search course materials"
                    disabled={loading}
                    required
                />

                <select
                    value={method}
                    onChange={e => setMethod(e.target.value)}
                    disabled={loading}
                >
                    <option value="bm25">BM25</option>
                    <option value="tfidf">TF-IDF</option>
                </select>

                <button disabled={loading}>
                    {loading ? 'Searching...' : 'Search'}
                </button>
            </form>

            {error && <p>{error}</p>}

            {elapsed !== null && (
                <p>
                    {results.length} results returned
                    {' · '}
                    {elapsed.toFixed(0)} ms
                </p>
            )}

            {elapsed !== null && results.length === 0 && (
                <p>No results found. Try a different query.</p>
            )}

            {results.map((result, index) => (
                <article key={result.chunk_id}>
                    <div className="result-header">
                        <small>#{index + 1} · {result.doc_type}</small>
                        <small>Score: {result.score.toFixed(3)}</small>
                    </div>

                    <h2>{highlight(result.title, submittedQuery)}</h2>

                    <small>{result.course}</small>

                    <p className="result-preview">
                        {highlight(preview(result.text), submittedQuery)}
                    </p>

                    {result.text.length > 25 && (
                        <details>
                            <summary>
                                <span className="read-more">Read full passage</span>
                                <span className="read-less">Show less</span>
                            </summary>

                            <p>{highlight(result.text, submittedQuery)}</p>
                        </details>
                    )}

                    <div className="result-source">
                        <small>Source: {result.source_file}
                                {result.section && ` · ${result.section}`}
                                {result.page != null && ` · PDF page ${result.page}`}
                        </small>
                    </div>
                </article>
            ))}
        </main>
    )
}

createRoot(document.getElementById('root')).render(<App />)