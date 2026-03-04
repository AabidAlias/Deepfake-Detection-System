import React, { useState } from 'react'
import HomePage from './pages/HomePage.jsx'
import ResultsPage from './pages/ResultsPage.jsx'
import Navbar from './components/Navbar.jsx'

/**
 * Root application component.
 * Manages top-level state: whether we have results to show.
 */
function App() {
  const [results, setResults] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)

  const handleReset = () => {
    setResults(null)
    setPreviewUrl(null)
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar onReset={results ? handleReset : null} />

      <main className="flex-1">
        {results ? (
          <ResultsPage
            results={results}
            previewUrl={previewUrl}
            onReset={handleReset}
          />
        ) : (
          <HomePage
            onResults={(data, url) => {
              setResults(data)
              setPreviewUrl(url)
            }}
          />
        )}
      </main>

      <footer className="border-t border-slate-800 py-4 text-center text-slate-500 text-sm">
        Deepfake Detection System · Powered by Fine-Tuned ResNet18 + Grad-CAM
      </footer>
    </div>
  )
}

export default App
