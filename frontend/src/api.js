export function currentUserId() {
  return localStorage.getItem('user_id')
}

async function send(url, options = {}) {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.error || 'Something went wrong')
  }

  return data
}

export function request(path, options = {}) {
  return send(`/users/${currentUserId()}${path}`, options)
}

export function account(action, details) {
  return send(`/users/${action}`, { method: 'POST', body: JSON.stringify(details) })
}
