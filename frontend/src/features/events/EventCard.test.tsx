import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import type { Event } from '@/types'
import { EventCard } from './EventCard'

const futureEvent: Event = {
  id: 1,
  event_code: 'FUTURE001',
  name: 'Future Festival',
  venue: 'Chennai',
  category: 'Music',
  event_datetime: '2027-06-20T10:00:00Z',
  ticket_price: 49_900,
  available_seats: 10,
}

describe('EventCard', () => {
  it('disables booking for sold-out and already-started events', () => {
    const onBook = vi.fn()

    const { rerender } = render(
      <EventCard {...futureEvent} available_seats={0} onBook={onBook} />,
    )

    expect(screen.getByRole('button', { name: 'Sold out' })).toBeDisabled()

    rerender(
      <EventCard
        {...futureEvent}
        event_datetime="2020-01-01T10:00:00Z"
        onBook={onBook}
      />,
    )

    expect(screen.getByRole('button', { name: 'Event started' })).toBeDisabled()
    expect(onBook).not.toHaveBeenCalled()
  })

  it('opens booking from an available event card', () => {
    const onBook = vi.fn()

    render(<EventCard {...futureEvent} onBook={onBook} />)

    fireEvent.click(screen.getByRole('button', { name: 'Book tickets' }))

    expect(onBook).toHaveBeenCalledWith(futureEvent)
  })
})
