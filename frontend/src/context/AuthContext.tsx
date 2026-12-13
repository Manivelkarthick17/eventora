import {
  useCallback,
  useMemo,
  useState,
  type ReactNode,
} from 'react'

import * as authApi from '@/api/auth'
import { AuthContext, type AuthContextValue } from '@/context/auth-context'
import {
  clearAuthSession,
  readAuthSession,
  storeAuthSession,
} from '@/lib/auth-storage'
import type { AuthSession, LoginCredentials, RegistrationDetails } from '@/types'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<AuthSession | null>(() =>
    readAuthSession(),
  )

  const signIn = useCallback(async (credentials: LoginCredentials) => {
    const response = await authApi.login(credentials)
    const nextSession: AuthSession = {
      access_token: response.access_token,
      user: response.user,
    }

    storeAuthSession(nextSession)
    setSession(nextSession)
  }, [])

  const signUp = useCallback(
    (details: RegistrationDetails) => authApi.register(details),
    [],
  )

  const logout = useCallback(() => {
    clearAuthSession()
    setSession(null)
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      user: session?.user ?? null,
      isAuthenticated: session !== null,
      isAdmin: session?.user.role === 'admin',
      signIn,
      signUp,
      logout,
    }),
    [logout, session, signIn, signUp],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
