import { useState } from 'react'

const ALLOWED_EXTENSIONS = ['.pdf', '.md']

function hasAllowedExtension(file) {
  const name = file.name.toLowerCase()
  return ALLOWED_EXTENSIONS.some((ext) => name.endsWith(ext))
}

function ResumeUploadForm({ onSubmit, loading }) {
  const [file, setFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [validationError, setValidationError] = useState(null)

  function handleSubmit(event) {
    event.preventDefault()
    if (!file) return setValidationError('Please choose a resume file.')
    if (!hasAllowedExtension(file)) {
      return setValidationError('Unsupported file type. Please upload a .pdf or .md resume.')
    }
    if (!jobDescription.trim()) return setValidationError('Job description cannot be empty.')
    setValidationError(null)
    onSubmit(file, jobDescription)
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1rem' }}>
      <label style={{ display: 'grid', gap: '0.25rem' }}>
        <strong>Resume (.pdf or .md)</strong>
        <input
          type="file"
          accept=".pdf,.md"
          onChange={(e) => setFile(e.target.files[0] ?? null)}
          disabled={loading}
        />
      </label>
      <label style={{ display: 'grid', gap: '0.25rem' }}>
        <strong>Job description</strong>
        <textarea
          rows={10}
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Paste the job description here"
          disabled={loading}
        />
      </label>
      {validationError && <p style={{ color: 'crimson', margin: 0 }}>{validationError}</p>}
      <button type="submit" disabled={loading} style={{ justifySelf: 'start' }}>
        {loading ? 'Analyzing…' : 'Analyze resume'}
      </button>
    </form>
  )
}

export default ResumeUploadForm
