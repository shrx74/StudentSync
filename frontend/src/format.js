export function money(amount) {
  return `$${Number(amount).toFixed(2)}`
}

export function dateTime(value) {
  const date = new Date(value)
  const day = date.toLocaleDateString('en-CA')
  const time = date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
  return `${day}, ${time}`
}

export function clockTime(value) {
  return new Date(value).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
}

export function isoDate(date) {
  return date.toLocaleDateString('en-CA')
}

export function addDays(day, amount) {
  const date = new Date(`${day}T00:00`)
  date.setDate(date.getDate() + amount)
  return isoDate(date)
}

export function weekday(day) {
  return new Date(`${day}T00:00`).toLocaleDateString('en-US', { weekday: 'long' })
}
