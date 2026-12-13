import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as bookingsApi from '@/api/bookings'
import type { BookingHistory } from '@/types'
import { BookingsPage } from './BookingsPage'

vi.mock('@/api/bookings', () => ({
  listMyBookings: vi.fn(),
  cancelBooking: vi.fn(),
}))

const confirmedBooking: BookingHistory = {
  id: 21,
  user_id: 7,
  event_id: 3,
  ticket_count: 2,
  total_price: 99_800,
  booked_at: '2026-12-01T10:00:00Z',
  status: 'confirmed',
  event: {
    id: 3,
    event_code: 'MUSIC003',
    name: 'Chennai Jazz Night',
    venue: 'Island Grounds',
    category: 'Music',
    event_datetime: '2027-06-20T10:00:00Z',
    ticket_price: 49_900,
    available_seats: 48,
  },
}

describe('BookingsPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(bookingsApi.listMyBookings).mockResolvedValue([confirmedBooking])
    vi.mocked(bookingsApi.cancelBooking).mockResolvedValue({
      ...confirmedBooking,
      status: 'cancelled',
    })
  })

  it('cancels an eligible booking only after confirmation and refreshes history', async () => {
    vi.mocked(bookingsApi.listMyBookings)
      .mockResolvedValueOnce([confirmedBooking])
      .mockResolvedValueOnce([{ ...confirmedBooking, status: 'cancelled' }])

    render(<BookingsPage />)

    expect(await screen.findByText('Chennai Jazz Night')).toBeInTheDocument()
    expect(screen.getByText('₹998.00')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Cancel booking' }))

    expect(
      screen.getByRole('dialog', { name: 'Cancel this booking?' }),
    ).toBeInTheDocument()
    expect(bookingsApi.cancelBooking).not.toHaveBeenCalled()

    fireEvent.click(screen.getByRole('button', { name: 'Confirm cancellation' }))

    await waitFor(() => {
      expect(bookingsApi.cancelBooking).toHaveBeenCalledWith(21)
      expect(screen.getByText('Cancelled')).toBeInTheDocument()
    })
    expect(bookingsApi.listMyBookings).toHaveBeenCalledTimes(2)
  })

  it('hides cancellation for an event that has already started', async () => {
    vi.mocked(bookingsApi.listMyBookings).mockResolvedValue([
      {
        ...confirmedBooking,
        event: {
          ...confirmedBooking.event,
          event_datetime: '2020-06-20T10:00:00Z',
        },
      },
    ])

    render(<BookingsPage />)

    expect(await screen.findByText('Chennai Jazz Night')).toBeInTheDocument()
    expect(
      screen.queryByRole('button', { name: 'Cancel booking' }),
    ).not.toBeInTheDocument()
  })
})
