function RecommendationList({ title, items }) {
  return (
    <section>
      <h3 style={{ marginBottom: '0.25rem' }}>{title}</h3>
      {items.length === 0 ? (
        <p style={{ margin: 0, color: '#666' }}>Nothing to flag.</p>
      ) : (
        <ul style={{ margin: 0 }}>
          {items.map((item, i) => (
            <li key={i}>{item}</li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default RecommendationList
