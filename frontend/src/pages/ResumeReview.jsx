import { useState } from 'react'
import { analyzeResume } from '../api/resume.js'
import AnalysisReport from '../components/AnalysisReport.jsx'
import ResumeUploadForm from '../components/ResumeUploadForm.jsx'

function ResumeReview() {
  const [loading, setLoading] = useState(false)
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)

  async function handleSubmit(file, jobDescription) {
    setLoading(true)
    setError(null)
    setReport(null)
    try {
      setReport(await analyzeResume(file, jobDescription))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <ResumeUploadForm onSubmit={handleSubmit} loading={loading} />
      {error && <p style={{ marginTop: '1rem', color: 'crimson' }}>Error: {error}</p>}
      {report && <AnalysisReport report={report} />}
    </>
  )
}

export default ResumeReview
