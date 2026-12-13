import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { AuthProvider } from '@/context/AuthContext'
import type { AuthSession } from '@/types'
import { ProtectedRoute } from './ProtectedRoute'

function renderAdminRoute(session: AuthSession | null, initialPath = '/admin') {
  window.localStorage.clear()
  if (session) {
    window.localStorage.setItem('eventora.auth', JSON.stringify(session))
  }

  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <AuthProvider>
        <Routes>
          <Route element={<ProtectedRoute requireAdmin />}>
            <Route path="/admin" element={<h1>Admin tools</h1>} />
          </Route>
          <Route path="/login" element={<h1>Sign in required</h1>} />
          <Route path="/" element={<h1>Event discovery</h1>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  )
}

describe('ProtectedRoute', () => {
  it('redirects signed-out visitors to sign in', () => {
    renderAdminRoute(null)

    expect(screen.getByRole('heading', { name: 'Sign in required' })).toBeInTheDocument()
  })

  it('does not allow a customer into the admin area', () => {
    renderAdminRoute({
      access_token: 'customer.jwt',
      user: {
        id: 1,
        name: 'Customer',
        email: 'customer@example.com',
        role: 'customer',
      },
    })

    expect(screen.getByRole('heading', { name: 'Event discovery' })).toBeInTheDocument()
  })
})
