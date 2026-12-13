import type { AxiosAdapter } from 'axios'
import { afterEach, describe, expect, it } from 'vitest'

import { apiClient } from './client'

const originalAdapter = apiClient.defaults.adapter

afterEach(() => {
  apiClient.defaults.adapter = originalAdapter
  window.localStorage.clear()
})

describe('apiClient', () => {
  it('sends the stored JWT as a bearer token to relative API endpoints', async () => {
    window.localStorage.setItem(
      'eventora.auth',
      JSON.stringify({
        access_token: 'signed.jwt.token',
        user: {
          id: 2,
          name: 'Customer',
          email: 'customer@example.com',
          role: 'customer',
        },
      }),
    )

    let requestUrl = ''
    let authorization = ''
    const adapter: AxiosAdapter = async (config) => {
      requestUrl = config.url ?? ''
      const tokenHeader = config.headers.get('Authorization')
      authorization = typeof tokenHeader === 'string' ? tokenHeader : ''

      return {
        data: [],
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      }
    }
    apiClient.defaults.adapter = adapter

    await apiClient.get('/events')

    expect(requestUrl).toBe('/events')
    expect(authorization).toBe('Bearer signed.jwt.token')
  })
})
