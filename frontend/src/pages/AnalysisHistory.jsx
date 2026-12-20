import { useEffect, useState } from 'react'
import { getAnalysis, listAnalyses } from '../api/analyses.js'
import AnalysisReport from '../components/AnalysisReport.jsx'
import HistoryList from '../components/HistoryList.jsx'
import { formatDate } from '../utils/formatDate.js'

function AnalysisHistory() {
  const [analyses, setAnalyses] = useState(null)
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    listAnalyses()
      .then(setAnalyses)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  async function handleSelect(id) {
    setLoading(true)
    setError(null)
    try {
      setSelected(await getAnalysis(id))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <p>Loading…</p>
  const errorMessage = error && <p style={{ color: 'crimson' }}>Error: {error}</p>
  if (!analyses) return errorMessage

  if (selected) {
    return (
      <section>
        <button onClick={() => setSelected(null)}>← Back to history</button>
        <p style={{ color: '#666' }}>
          {selected.resume_filename} · {formatDate(selected.created_at)}
        </p>
        <AnalysisReport report={selected} />
        <details style={{ marginTop: '1.5rem' }}>
          <summary>Job description</summary>
          <p style={{ whiteSpace: 'pre-wrap' }}>{selected.job_description}</p>
        </details>
      </section>
    )
  }

  return (
    <>
      {errorMessage}
      <HistoryList analyses={analyses} onSelect={handleSelect} />
    </>
  )
}

export default AnalysisHistory
