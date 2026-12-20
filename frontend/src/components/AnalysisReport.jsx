import RecommendationList from './RecommendationList.jsx'

const TIER_COLORS = {
  'Strong fit': '#1a7f37',
  'Good fit': '#2f6fd6',
  'Moderate fit': '#b7791f',
  'Weak fit': '#c53030',
}

const SECTIONS = [
  { key: 'missing_keywords', title: 'Missing keywords' },
  { key: 'skill_gaps', title: 'Skill gaps' },
  { key: 'phrasing_suggestions', title: 'Phrasing suggestions' },
  { key: 'formatting_notes', title: 'Formatting notes' },
]

function AnalysisReport({ report }) {
  return (
    <article style={{ display: 'grid', gap: '1rem', marginTop: '2rem' }}>
      <header>
        <h2 style={{ margin: 0 }}>
          Fitment score: {report.score}/100{' '}
          <span style={{ color: TIER_COLORS[report.tier] }}>({report.tier})</span>
        </h2>
        <p>{report.summary}</p>
      </header>
      {SECTIONS.map(({ key, title }) => (
        <RecommendationList key={key} title={title} items={report[key]} />
      ))}
    </article>
  )
}

export default AnalysisReport
