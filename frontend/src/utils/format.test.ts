import { describe, expect, it } from 'vitest'

import { formatDateTime, formatPrice } from './format'

describe('formatPrice', () => {
  it('converts integer paise to Indian rupees', () => {
    expect(formatPrice(49_900)).toBe('₹499.00')
  })

  it('formats a free event without losing zero paise', () => {
    expect(formatPrice(0)).toBe('₹0.00')
  })
})

describe('formatDateTime', () => {
  it('displays UTC timestamps in Indian Standard Time', () => {
    expect(formatDateTime('2027-06-20T10:00:00Z')).toContain('3:30 pm')
  })
})
