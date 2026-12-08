import { useState } from 'react'
import { FaChevronLeft, FaChevronRight } from 'react-icons/fa'

function SavingsTile({ goals }) {
  const [index, setIndex] = useState(0)

  if (goals.length === 0) {
    return (
      <div className="tile">
        <div className="item-small">Savings target</div>
        <div className="tile-value">No target yet</div>
      </div>
    )
  }

  const goal = goals[index % goals.length]

  function move(step) {
    setIndex((index + step + goals.length) % goals.length)
  }

  return (
    <div className="tile">
      <div className="tile-label">
        <div className="item-small">{goal.label}</div>
        {goals.length > 1 && (
          <div className="plain-arrows">
            <button type="button" onClick={() => move(-1)} aria-label="Previous goal"><FaChevronLeft /></button>
            <button type="button" onClick={() => move(1)} aria-label="Next goal"><FaChevronRight /></button>
          </div>
        )}
      </div>
      <div className="tile-value">{goal.value}</div>
      <div className="progress-track">
        <div className="progress-fill" style={{ width: `${goal.progress}%` }}></div>
      </div>
      {goal.completed && <div className="goal-reached">Goal reached</div>}
    </div>
  )
}

export default SavingsTile
