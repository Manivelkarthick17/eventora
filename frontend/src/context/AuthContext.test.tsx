import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as authApi from '@/api/auth'
import { AuthProvider } from './AuthContext'
import { useAuth } from './useAuth'

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
}))

function AuthProbe() {
  const { user, signIn, logout } = useAuth()

  return (
    <div>
      <output>{user?.role ?? 'signed-out'}</output>
      <button
        onClick={() =>
          void signIn({ email: 'admin@example.com', password: 'secure-pass' })
        }
      >
        Sign in
      </button>
      <button onClick={logout}>Sign out</button>
    </div>
  )
}

describe('AuthProvider', () => {
  beforeEach(() => {
    window.localStorage.clear()
    vi.clearAllMocks()
  })

  it('persists the returned JWT and user role, then clears both on logout', async () => {
    vi.mocked(authApi.login).mockResolvedValue({
      access_token: 'signed.jwt.token',
      token_type: 'bearer',
      user: {
        id: 8,
        name: 'Eventora Admin',
        email: 'admin@example.com',
        role: 'admin',
      },
    })

    render(
      <AuthProvider>
        <AuthProbe />
      </AuthProvider>,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))

    await waitFor(() => {
      expect(screen.getByText('admin')).toBeInTheDocument()
      expect(window.localStorage.getItem('eventora.auth')).toContain(
        'signed.jwt.token',
      )
    })

    fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))

    expect(screen.getByText('signed-out')).toBeInTheDocument()
    expect(window.localStorage.getItem('eventora.auth')).toBeNull()
  })
})
