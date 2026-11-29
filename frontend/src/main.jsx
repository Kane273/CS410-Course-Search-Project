import React from 'react'
import { createRoot } from 'react-dom/client'

function App() {
    return (
        <main>
            <h1>CS410 Course Search</h1>
            <input placeholder="Search course materials" />
            <button>Search</button>
        </main>
    )
}

createRoot(document.getElementById('root')).render(<App />)