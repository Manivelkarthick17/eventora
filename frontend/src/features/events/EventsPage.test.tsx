import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as eventsApi from '@/api/events'
import type { Event } from '@/types'
import { EventsPage } from './EventsPage'

vi.mock('@/api/events', () => ({
  listEvents: vi.fn(),
  searchEvents: vi.fn(),
  bookEvent: vi.fn(),
}))

const event: Event = {
  id: 1,
  event_code: 'MUSIC001',
  name: 'Chennai Jazz Night',
  venue: 'Island Grounds',
  category: 'Music',
  event_datetime: '2027-06-20T10:00:00Z',
  ticket_price: 49_900,
  available_seats: 80,
}

describe('EventsPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(eventsApi.listEvents).mockResolvedValue([event])
    vi.mocked(eventsApi.searchEvents).mockResolvedValue([])
  })

  it('searches and filters by name, venue, category, dates, and rupee price', async () => {
    render(<EventsPage />)

    expect(
      await screen.findByRole('heading', { name: 'Chennai Jazz Night' }),
    ).toBeInTheDocument()

    fireEvent.change(screen.getByLabelText('Event name'), {
      target: { value: 'jazz' },
    })
    fireEvent.change(screen.getByLabelText('Venue'), {
      target: { value: 'Island' },
    })
    fireEvent.change(screen.getByLabelText('Category'), {
      target: { value: 'Music' },
    })
    fireEvent.change(screen.getByLabelText('From'), {
      target: { value: '2027-06-01' },
    })
    fireEvent.change(screen.getByLabelText('To'), {
      target: { value: '2027-06-30' },
    })
    fireEvent.change(screen.getByLabelText('Minimum price'), {
      target: { value: '150' },
    })
    fireEvent.change(screen.getByLabelText('Maximum price'), {
      target: { value: '900' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Show events' }))

    await waitFor(() => {
      expect(eventsApi.searchEvents).toHaveBeenCalledWith(
        {
          name: 'jazz',
          venue: 'Island',
          category: 'Music',
          date_from: '2027-06-01',
          date_to: '2027-06-30',
          min_price: 15_000,
          max_price: 90_000,
        },
      )
    })

    expect(await screen.findByText('No events match these filters')).toBeInTheDocument()
  })

  it('shows a recoverable error when event loading fails', async () => {
    vi.mocked(eventsApi.listEvents).mockRejectedValueOnce(
      new Error('Events are unavailable'),
    )

    render(<EventsPage />)

    expect(await screen.findByText('Events are unavailable')).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Try again' }),
    ).toBeInTheDocument()
  })
})
