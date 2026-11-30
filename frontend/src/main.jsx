import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

function App() {
    const [query, setQuery] = useState('')
    const [method, setMethod] = useState('bm25')
    const [results, setResults] = useState([])
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const [elapsed, setElapsed] = useState(null)

    async function search(event) {
        event.preventDefault()

        if (!query.trim() || loading) return

        setError('')
        setResults([])
        setElapsed(null)
        setLoading(true)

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

            {results.map(result => (
                <article key={result.chunk_id}>
                    <h2>{result.title}</h2>
                    <small>{result.course} | {result.doc_type}</small>
                    <p>{result.text}</p>
                    <small>Source: {result.source_file}</small>
                    <p>Score: {result.score}</p>
                </article>
            ))}
        </main>
    )
}

createRoot(document.getElementById('root')).render(<App />)