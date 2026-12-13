import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as eventsApi from '@/api/events'
import type { Event } from '@/types'
import { BookingDialog } from './BookingDialog'

vi.mock('@/api/events', () => ({
  bookEvent: vi.fn(),
}))

const event: Event = {
  id: 12,
  event_code: 'MUSIC012',
  name: 'Chennai Jazz Night',
  venue: 'Island Grounds',
  category: 'Music',
  event_datetime: '2027-06-20T10:00:00Z',
  ticket_price: 49_900,
  available_seats: 5,
}

describe('BookingDialog', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(eventsApi.bookEvent).mockResolvedValue()
  })

  it('calculates the paise total and refreshes after a confirmed booking', async () => {
    const onBooked = vi.fn()

    render(
      <BookingDialog
        event={event}
        open
        onClose={vi.fn()}
        onBooked={onBooked}
      />,
    )

    fireEvent.change(screen.getByLabelText('Ticket quantity'), {
      target: { value: '2' },
    })

    expect(screen.getByText('₹998.00')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Confirm booking' }))

    await waitFor(() => {
      expect(eventsApi.bookEvent).toHaveBeenCalledWith(12, 2)
      expect(onBooked).toHaveBeenCalledOnce()
    })
  })
})
