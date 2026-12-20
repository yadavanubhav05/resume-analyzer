import { useState } from 'react'
import AnalysisHistory from './pages/AnalysisHistory.jsx'
import ResumeReview from './pages/ResumeReview.jsx'

const TABS = [
  { key: 'analyze', label: 'Analyze' },
  { key: 'history', label: 'History' },
]

function App() {
  const [tab, setTab] = useState('analyze')

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 720, margin: '3rem auto', padding: '0 1rem' }}>
      <h1>Resume Analyzer</h1>
      <nav style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem' }}>
        {TABS.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            aria-pressed={tab === key}
            style={{ fontWeight: tab === key ? 'bold' : 'normal' }}
          >
            {label}
          </button>
        ))}
      </nav>
      {tab === 'analyze' ? (
        <>
          <p>Upload your resume and paste a job description to get a fitment score and recommendations.</p>
          <ResumeReview />
        </>
      ) : (
        <AnalysisHistory />
      )}
    </main>
  )
}

export default App
