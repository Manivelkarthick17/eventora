import type { AuthSession, UserRole } from '@/types'

const SESSION_KEY = 'eventora.auth'

function isAuthSession(value: unknown): value is AuthSession {
  if (typeof value !== 'object' || value === null) {
    return false
  }

  const session = value as Partial<AuthSession>
  const user = session.user

  return (
    typeof session.access_token === 'string' &&
    session.access_token.length > 0 &&
    typeof user === 'object' &&
    user !== null &&
    typeof user.id === 'number' &&
    typeof user.name === 'string' &&
    typeof user.email === 'string' &&
    (user.role === 'customer' || user.role === 'admin')
  )
}

export function readAuthSession(): AuthSession | null {
  if (typeof window === 'undefined') {
    return null
  }

  const rawSession = window.localStorage.getItem(SESSION_KEY)

  if (rawSession === null) {
    return null
  }

  let parsed: unknown

  try {
    parsed = JSON.parse(rawSession)
  } catch (error) {
    if (!(error instanceof SyntaxError)) {
      throw error
    }

    window.localStorage.removeItem(SESSION_KEY)
    return null
  }

  if (!isAuthSession(parsed)) {
    window.localStorage.removeItem(SESSION_KEY)
    return null
  }

  return parsed
}

export function storeAuthSession(session: AuthSession): void {
  if (typeof window === 'undefined') {
    return
  }

  window.localStorage.setItem(SESSION_KEY, JSON.stringify(session))
}

export function clearAuthSession(): void {
  if (typeof window === 'undefined') {
    return
  }

  window.localStorage.removeItem(SESSION_KEY)
}

export function readAccessToken(): string | null {
  return readAuthSession()?.access_token ?? null
}

export function isUserRole(value: unknown): value is UserRole {
  return value === 'customer' || value === 'admin'
}
