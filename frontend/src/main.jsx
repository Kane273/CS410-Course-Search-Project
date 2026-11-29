import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

function App() {
    const [query, setQuery] = useState('')
    const [method, setMethod] = useState('bm25')
    const [results, setResults] = useState([])
    const [error, setError] = useState('')

    async function search(event) {
        event.preventDefault()
        setError('')

        const params = new URLSearchParams({ q: query, method })

        try {
            const response = await fetch(`/search?${params}`)
            if (!response.ok) throw new Error()
            setResults(await response.json())
        } catch {
            setError('Search failed')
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
                    required
                />

                <select
                    value={method}
                    onChange={e => setMethod(e.target.value)}
                >
                    <option value="bm25">BM25</option>
                    <option value="tfidf">TF-IDF</option>
                </select>

                <button>Search</button>
            </form>

            {error && <p>{error}</p>}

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