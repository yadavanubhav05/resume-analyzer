import { formatDate } from '../utils/formatDate.js'
import { TIER_COLORS } from '../utils/tierColors.js'

const cellStyle = { padding: '0.5rem', borderBottom: '1px solid #ddd', textAlign: 'left' }

function HistoryList({ analyses, onSelect }) {
  if (analyses.length === 0) {
    return <p style={{ color: '#666' }}>No analyses yet. Run one from the Analyze tab.</p>
  }

  return (
    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
      <thead>
        <tr>
          <th style={cellStyle}>Date</th>
          <th style={cellStyle}>Resume</th>
          <th style={cellStyle}>Score</th>
        </tr>
      </thead>
      <tbody>
        {analyses.map((a) => (
          <tr key={a.id} onClick={() => onSelect(a.id)} style={{ cursor: 'pointer' }}>
            <td style={cellStyle}>{formatDate(a.created_at)}</td>
            <td style={cellStyle}>{a.resume_filename}</td>
            <td style={cellStyle}>
              {a.score}/100 <span style={{ color: TIER_COLORS[a.tier] }}>({a.tier})</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export default HistoryList
