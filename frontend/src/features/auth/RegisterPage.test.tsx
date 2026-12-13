import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as authApi from '@/api/auth'
import { AuthProvider } from '@/context/AuthContext'
import { LoginPage } from './LoginPage'
import { RegisterPage } from './RegisterPage'

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
}))

describe('RegisterPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('creates a customer account and carries the email to sign in', async () => {
    vi.mocked(authApi.register).mockResolvedValue({
      id: 11,
      name: 'Ravi',
      email: 'ravi@example.com',
      role: 'customer',
    })

    render(
      <MemoryRouter initialEntries={['/register']}>
        <AuthProvider>
          <Routes>
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/login" element={<LoginPage />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Your name'), {
      target: { value: 'Ravi' },
    })
    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'ravi@example.com' },
    })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'SecurePass123' },
    })
    fireEvent.change(screen.getByLabelText('Confirm'), {
      target: { value: 'SecurePass123' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Create your account' }))

    expect(await screen.findByLabelText('Email address')).toHaveValue(
      'ravi@example.com',
    )
    expect(authApi.register).toHaveBeenCalledWith({
      name: 'Ravi',
      email: 'ravi@example.com',
      password: 'SecurePass123',
    })
  })

  it('rejects mismatched passwords before sending a request', async () => {
    render(
      <MemoryRouter initialEntries={['/register']}>
        <AuthProvider>
          <Routes>
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/login" element={<h1>Sign in</h1>} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Your name'), {
      target: { value: 'Ravi' },
    })
    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'ravi@example.com' },
    })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'SecurePass123' },
    })
    fireEvent.change(screen.getByLabelText('Confirm'), {
      target: { value: 'DifferentPass123' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Create your account' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Your passwords do not match.',
    )
    expect(authApi.register).not.toHaveBeenCalled()
  })
})
