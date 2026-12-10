import { useEffect, useState } from 'react'
import { FaRegClock, FaPlus, FaBookOpen } from 'react-icons/fa'
import { request } from '../api'
import { clockTime, dateTime } from '../format'

const TASK_TYPES = ['assignment', 'project', 'quiz', 'exam', 'other']
const EMPTY_TASK = { title: '', due_date: '', task_type: 'assignment' }
const EMPTY_SESSION = { title: '', start_time: '', end_time: '' }

function AcademicsPage() {
  const [tasks, setTasks] = useState([])
  const [form, setForm] = useState(EMPTY_TASK)
  const [error, setError] = useState('')
  const [sessions, setSessions] = useState([])
  const [session, setSession] = useState(EMPTY_SESSION)
  const [sessionError, setSessionError] = useState('')

  function loadTasks() {
    request('/tasks')
      .then(setTasks)
      .catch((err) => setError(err.message))
  }

  function loadSessions() {
    request('/study-sessions')
      .then(setSessions)
      .catch((err) => setSessionError(err.message))
  }

  useEffect(() => {
    loadTasks()
    loadSessions()
  }, [])

  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  function handleSubmit(event) {
    event.preventDefault()
    setError('')

    const task = { ...form, due_date: form.due_date && new Date(form.due_date).toISOString() }

    request('/tasks', { method: 'POST', body: JSON.stringify(task) })
      .then(() => {
        setForm(EMPTY_TASK)
        loadTasks()
      })
      .catch((err) => setError(err.message))
  }

  function handleDelete(taskId) {
    request(`/tasks/${taskId}`, { method: 'DELETE' })
      .then(loadTasks)
      .catch((err) => setError(err.message))
  }

  function handleSessionChange(event) {
    setSession({ ...session, [event.target.name]: event.target.value })
  }

  function handleSessionSubmit(event) {
    event.preventDefault()
    setSessionError('')

    const newSession = {
      title: session.title,
      start_time: session.start_time && new Date(session.start_time).toISOString(),
      end_time: session.end_time && new Date(session.end_time).toISOString(),
    }

    request('/study-sessions', { method: 'POST', body: JSON.stringify(newSession) })
      .then(() => {
        setSession(EMPTY_SESSION)
        loadSessions()
      })
      .catch((err) => setSessionError(err.message))
  }

  function handleSessionDelete(sessionId) {
    request(`/study-sessions/${sessionId}`, { method: 'DELETE' })
      .then(loadSessions)
      .catch((err) => setSessionError(err.message))
  }

  return (
    <>
      <h1>Academics</h1>
      <div className="panels">
        <section className="panel">
          <h2><FaPlus /> Add a Task</h2>
          <form className="form" onSubmit={handleSubmit}>
            <label>
              Title
              <input name="title" value={form.title} onChange={handleChange} />
            </label>
            <label>
              Due date
              <input type="datetime-local" name="due_date" value={form.due_date} onChange={handleChange} />
            </label>
            <label>
              Type
              <select name="task_type" value={form.task_type} onChange={handleChange}>
                {TASK_TYPES.map((type) => (
                  <option key={type} value={type}>{type}</option>
                ))}
              </select>
            </label>
            {error && <p className="error">{error}</p>}
            <button type="submit" className="button">Add task</button>
          </form>
        </section>

        <section className="panel">
          <h2><FaRegClock /> Tasks</h2>
          <div className="items">
            {tasks.length === 0 && <p className="empty">No tasks yet.</p>}
            {tasks.map((task) => (
              <div className="item" key={task.task_id}>
                <div>
                  <div className="item-title">{task.title}</div>
                  <div className="item-small">{task.task_type} · {dateTime(task.due_date)}</div>
                </div>
                <button type="button" className="link-button" onClick={() => handleDelete(task.task_id)}>
                  Delete
                </button>
              </div>
            ))}
          </div>
        </section>

        <section className="panel">
          <h2><FaPlus /> Add a Study Session</h2>
          <form className="form" onSubmit={handleSessionSubmit}>
            <label>
              Title
              <input name="title" value={session.title} onChange={handleSessionChange} />
            </label>
            <label>
              Start
              <input type="datetime-local" name="start_time" value={session.start_time} onChange={handleSessionChange} />
            </label>
            <label>
              End
              <input type="datetime-local" name="end_time" value={session.end_time} onChange={handleSessionChange} />
            </label>
            {sessionError && <p className="error">{sessionError}</p>}
            <button type="submit" className="button">Add study session</button>
          </form>
        </section>

        <section className="panel">
          <h2><FaBookOpen /> Study Sessions</h2>
          <div className="items">
            {sessions.length === 0 && <p className="empty">No study sessions yet.</p>}
            {sessions.map((item) => (
              <div className="item" key={item.session_id}>
                <div>
                  <div className="item-title">{item.title}</div>
                  <div className="item-small">{dateTime(item.start_time)} – {clockTime(item.end_time)}</div>
                </div>
                <button type="button" className="link-button" onClick={() => handleSessionDelete(item.session_id)}>
                  Delete
                </button>
              </div>
            ))}
          </div>
        </section>
      </div>
    </>
  )
}

export default AcademicsPage
