import { useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import { AuthLayout } from '@/components/layout/AuthLayout'
import { useAuth } from '@/context/useAuth'
import { getApiErrorMessage } from '@/utils/api-error'

interface LoginLocationState {
  from?: {
    pathname?: string
  }
  email?: string
}

export function LoginPage() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const locationState = location.state as LoginLocationState | null
  const [email, setEmail] = useState(locationState?.email ?? '')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setPending(true)

    try {
      await signIn({ email: email.trim(), password })
      navigate(locationState?.from?.pathname ?? '/', { replace: true })
    } catch (loginError) {
      setError(getApiErrorMessage(loginError, 'Sign in failed. Please try again.'))
    } finally {
      setPending(false)
    }
  }

  return (
    <AuthLayout
      description="Sign in to pick up where your next great night begins."
      kicker="WELCOME BACK"
      title="Your next story awaits."
    >
      <form className="auth-form" onSubmit={submit}>
        <label className="form-field">
          <span>Email address</span>
          <input
            autoComplete="email"
            autoFocus
            onChange={(change) => setEmail(change.target.value)}
            placeholder="you@example.com"
            required
            type="email"
            value={email}
          />
        </label>
        <label className="form-field">
          <span>Password</span>
          <input
            autoComplete="current-password"
            onChange={(change) => setPassword(change.target.value)}
            placeholder="Enter your password"
            required
            type="password"
            value={password}
          />
        </label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="button button-dark button-full auth-submit" disabled={pending}>
          {pending ? 'Signing in…' : 'Sign in'}
          <span aria-hidden="true">↗</span>
        </button>
      </form>
      <p className="auth-switch">
        New to Eventora? <Link to="/register">Create an account</Link>
      </p>
    </AuthLayout>
  )
}
