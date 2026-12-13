import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { AuthLayout } from '@/components/layout/AuthLayout'
import { useAuth } from '@/context/useAuth'
import { getApiErrorMessage } from '@/utils/api-error'

export function RegisterPage() {
  const { signUp } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    if (password.length < 8) {
      setError('Use at least 8 characters for your password.')
      return
    }

    if (password !== confirmPassword) {
      setError('Your passwords do not match.')
      return
    }

    setPending(true)

    try {
      await signUp({ name: name.trim(), email: email.trim(), password })
      toast.success('Account created. You can sign in now.')
      navigate('/login', { replace: true, state: { email: email.trim() } })
    } catch (registrationError) {
      setError(
        getApiErrorMessage(registrationError, 'Registration could not be completed'),
      )
    } finally {
      setPending(false)
    }
  }

  return (
    <AuthLayout
      description="One account, a whole city of stories waiting to happen."
      kicker="YOUR INVITATION"
      title="Make your plans count."
    >
      <form className="auth-form" onSubmit={submit}>
        <label className="form-field">
          <span>Your name</span>
          <input
            autoComplete="name"
            autoFocus
            maxLength={100}
            onChange={(change) => setName(change.target.value)}
            placeholder="How should we call you?"
            required
            value={name}
          />
        </label>
        <label className="form-field">
          <span>Email address</span>
          <input
            autoComplete="email"
            onChange={(change) => setEmail(change.target.value)}
            placeholder="you@example.com"
            required
            type="email"
            value={email}
          />
        </label>
        <div className="form-row">
          <label className="form-field">
            <span>Password</span>
            <input
              autoComplete="new-password"
              minLength={8}
              onChange={(change) => setPassword(change.target.value)}
              placeholder="8+ characters"
              required
              type="password"
              value={password}
            />
          </label>
          <label className="form-field">
            <span>Confirm</span>
            <input
              autoComplete="new-password"
              onChange={(change) => setConfirmPassword(change.target.value)}
              placeholder="Repeat password"
              required
              type="password"
              value={confirmPassword}
            />
          </label>
        </div>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="button button-dark button-full auth-submit" disabled={pending}>
          {pending ? 'Creating account…' : 'Create your account'}
          <span aria-hidden="true">↗</span>
        </button>
      </form>
      <p className="auth-switch">
        Already part of the story? <Link to="/login">Sign in</Link>
      </p>
    </AuthLayout>
  )
}
