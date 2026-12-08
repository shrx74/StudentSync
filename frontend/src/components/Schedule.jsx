import { useEffect, useState } from 'react'
import { FaRegCalendarAlt, FaChevronLeft, FaChevronRight } from 'react-icons/fa'
import ScheduleItem from './ScheduleItem'
import { request } from '../api'
import { toScheduleItems } from '../dashboard'
import { addDays, isoDate, weekday } from '../format'

function Schedule({ conflicts }) {
  const [day, setDay] = useState(isoDate(new Date()))
  const [items, setItems] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    setError('')
    request(`/schedule?date=${day}`)
      .then((schedule) => setItems(toScheduleItems(schedule, conflicts)))
      .catch((err) => setError(err.message))
  }, [day, conflicts])

  return (
    <section className="panel">
      <div className="panel-header">
        <h2><FaRegCalendarAlt /> Schedule</h2>
        <div className="date-picker">
          <button type="button" className="arrow-button" onClick={() => setDay(addDays(day, -1))} aria-label="Previous day">
            <FaChevronLeft />
          </button>
          <span className="item-small">{weekday(day)}</span>
          <input type="date" value={day} onChange={(event) => event.target.value && setDay(event.target.value)} />
          <button type="button" className="arrow-button" onClick={() => setDay(addDays(day, 1))} aria-label="Next day">
            <FaChevronRight />
          </button>
        </div>
      </div>
      <div className="items">
        {error && <p className="error">{error}</p>}
        {!error && items.length === 0 && <p className="empty">Nothing scheduled.</p>}
        {items.map((item) => (
          <ScheduleItem
            key={item.id}
            time={item.time}
            title={item.title}
            type={item.type}
            isConflict={item.isConflict}
          />
        ))}
      </div>
    </section>
  )
}

export default Schedule
