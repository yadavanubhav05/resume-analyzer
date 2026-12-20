import PingGemini from './components/PingGemini.jsx'

function App() {
  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 640, margin: '3rem auto', padding: '0 1rem' }}>
      <h1>Resume Analyzer</h1>
      <p>Stack smoke test: frontend → backend → Gemini.</p>
      <PingGemini />
    </main>
  )
}

export default App
