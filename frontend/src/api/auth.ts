import { apiClient } from './client'
import type {
  LoginCredentials,
  RegistrationDetails,
  User,
} from '@/types'

export interface LoginResponse {
  access_token: string
  token_type: 'bearer'
  user: User
}

export async function login(
  credentials: LoginCredentials,
): Promise<LoginResponse> {
  const response = await apiClient.post<LoginResponse>(
    '/auth/login',
    credentials,
  )

  return response.data
}

export async function register(
  details: RegistrationDetails,
): Promise<User> {
  const response = await apiClient.post<User>('/auth/register', details)

  return response.data
}
