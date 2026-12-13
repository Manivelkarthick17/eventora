import { createContext } from 'react'

import type {
  AuthSession,
  LoginCredentials,
  RegistrationDetails,
  User,
} from '@/types'

export interface AuthContextValue {
  session: AuthSession | null
  user: User | null
  isAuthenticated: boolean
  isAdmin: boolean
  signIn: (credentials: LoginCredentials) => Promise<void>
  signUp: (details: RegistrationDetails) => Promise<User>
  logout: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)
