import { useState } from 'react'
import { account } from '../api'

const EMPTY_FORM = { full_name: '', email: '', password: '' }

function LoginPage({ onLogin }) {
  const [registering, setRegistering] = useState(false)
  const [form, setForm] = useState(EMPTY_FORM)
  const [error, setError] = useState('')

  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  function handleSubmit(event) {
    event.preventDefault()
    setError('')

    account(registering ? 'register' : 'login', form)
      .then(onLogin)
      .catch((err) => setError(err.message))
  }

  function switchMode() {
    setRegistering(!registering)
    setForm(EMPTY_FORM)
    setError('')
  }

  return (
    <section className="panel login">
      <h2>{registering ? 'Create an Account' : 'Log In'}</h2>
      <form className="form" onSubmit={handleSubmit}>
        {registering && (
          <label>
            Full name
            <input name="full_name" value={form.full_name} onChange={handleChange} />
          </label>
        )}
        <label>
          Email
          <input type="email" name="email" value={form.email} onChange={handleChange} />
        </label>
        <label>
          Password
          <input type="password" name="password" value={form.password} onChange={handleChange} />
        </label>
        {error && <p className="error">{error}</p>}
        <button type="submit" className="button">{registering ? 'Create account' : 'Log in'}</button>
      </form>
      <button type="button" className="text-button" onClick={switchMode}>
        {registering ? 'Already have an account? Log in' : 'New here? Create an account'}
      </button>
    </section>
  )
}

export default LoginPage
