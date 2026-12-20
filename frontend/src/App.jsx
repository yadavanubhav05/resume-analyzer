import ResumeReview from './pages/ResumeReview.jsx'

function App() {
  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 720, margin: '3rem auto', padding: '0 1rem' }}>
      <h1>Resume Analyzer</h1>
      <p>Upload your resume and paste a job description to get a fitment score and recommendations.</p>
      <ResumeReview />
    </main>
  )
}

export default App
