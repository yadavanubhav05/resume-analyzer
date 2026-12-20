import { useState } from 'react'
import { pingGemini } from '../api/gemini.js'

function PingGemini() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function handleClick() {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await pingGemini())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section>
      <button onClick={handleClick} disabled={loading}>
        {loading ? 'Pinging Gemini…' : 'Ping Gemini'}
      </button>
      {result && (
        <div style={{ marginTop: '1rem' }}>
          <p><strong>Model:</strong> {result.model}</p>
          <p><strong>Response:</strong> {result.response}</p>
        </div>
      )}
      {error && <p style={{ marginTop: '1rem', color: 'crimson' }}>Error: {error}</p>}
    </section>
  )
}

export default PingGemini
