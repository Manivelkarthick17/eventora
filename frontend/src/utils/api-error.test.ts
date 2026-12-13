import { describe, expect, it } from 'vitest'

import { getApiErrorMessage } from './api-error'

describe('getApiErrorMessage', () => {
  it('uses the backend business-rule detail', () => {
    const error = {
      isAxiosError: true,
      message: 'Request failed',
      response: { data: { detail: 'Insufficient available seats' } },
    }

    expect(getApiErrorMessage(error, 'Something went wrong')).toBe(
      'Insufficient available seats',
    )
  })

  it('summarizes FastAPI validation details', () => {
    const error = {
      isAxiosError: true,
      response: {
        data: {
          detail: [
            { loc: ['body', 'name'], msg: 'Field required', type: 'missing' },
            { loc: ['body', 'email'], msg: 'Invalid email', type: 'value_error' },
          ],
        },
      },
    }

    expect(getApiErrorMessage(error, 'Something went wrong')).toBe(
      'Field required. Invalid email',
    )
  })

  it('uses the fallback when the error has no usable detail', () => {
    expect(getApiErrorMessage(null, 'Something went wrong')).toBe(
      'Something went wrong',
    )
  })
})
