import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as authApi from '@/api/auth'
import { AuthProvider } from '@/context/AuthContext'
import { LoginPage } from './LoginPage'

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
}))

describe('LoginPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    window.localStorage.clear()
  })

  it('signs the user in and navigates to the event lineup', async () => {
    vi.mocked(authApi.login).mockResolvedValue({
      access_token: 'valid.jwt',
      token_type: 'bearer',
      user: {
        id: 4,
        name: 'Asha',
        email: 'asha@example.com',
        role: 'customer',
      },
    })

    render(
      <MemoryRouter initialEntries={['/login']}>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<h1>Event lineup</h1>} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'asha@example.com' },
    })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'SecurePass123' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))

    expect(await screen.findByRole('heading', { name: 'Event lineup' })).toBeInTheDocument()
    await waitFor(() => {
      expect(authApi.login).toHaveBeenCalledWith({
        email: 'asha@example.com',
        password: 'SecurePass123',
      })
    })
  })

  it('shows backend authentication errors without losing form values', async () => {
    vi.mocked(authApi.login).mockRejectedValue({
      isAxiosError: true,
      response: { data: { detail: 'Invalid email or password' } },
    })

    render(
      <MemoryRouter initialEntries={['/login']}>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<h1>Event lineup</h1>} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'asha@example.com' },
    })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'WrongPassword' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Invalid email or password',
    )
    expect(screen.getByLabelText('Email address')).toHaveValue('asha@example.com')
  })
})
