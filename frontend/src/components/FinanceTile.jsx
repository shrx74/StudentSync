function FinanceTile({ label, value, progress, tone }) {
  return (
    <div className="tile">
      <div className="item-small">{label}</div>
      <div className={`tile-value ${tone || ''}`}>{value}</div>
      {progress !== undefined && (
        <div className="progress-track">
          <div className="progress-fill" style={{ width: `${progress}%` }}></div>
        </div>
      )}
    </div>
  )
}

export default FinanceTile
