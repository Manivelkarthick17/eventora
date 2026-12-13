import {
  fireEvent,
  render,
  screen,
  waitFor,
} from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as eventsApi from '@/api/events'
import type { Event } from '@/types'
import { AdminPage } from './AdminPage'

vi.mock('@/api/events', () => ({
  listEvents: vi.fn(),
  createEvent: vi.fn(),
  updateEvent: vi.fn(),
  deleteEvent: vi.fn(),
  addEventSeats: vi.fn(),
}))

const event: Event = {
  id: 8,
  event_code: 'ADMIN008',
  name: 'Design Forward',
  venue: 'Chennai Trade Centre',
  category: 'Design',
  event_datetime: '2027-06-20T10:00:00Z',
  ticket_price: 12_900,
  available_seats: 80,
}

describe('AdminPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(eventsApi.listEvents).mockResolvedValue([event])
    vi.mocked(eventsApi.createEvent).mockResolvedValue(event)
    vi.mocked(eventsApi.updateEvent).mockResolvedValue({
      ...event,
      name: 'Design Forward: Updated',
    })
    vi.mocked(eventsApi.addEventSeats).mockResolvedValue({
      ...event,
      available_seats: 100,
    })
    vi.mocked(eventsApi.deleteEvent).mockResolvedValue()
  })

  it('creates an event using integer paise and a UTC timestamp', async () => {
    render(<AdminPage />)

    fireEvent.click(await screen.findByRole('button', { name: 'Create event' }))

    fireEvent.change(screen.getByLabelText('Event code'), {
      target: { value: 'DESIGN021' },
    })
    fireEvent.change(screen.getByLabelText('Event name'), {
      target: { value: 'Design Forward' },
    })
    fireEvent.change(screen.getByLabelText('Venue'), {
      target: { value: 'Chennai Trade Centre' },
    })
    fireEvent.change(screen.getByLabelText('Category'), {
      target: { value: 'Design' },
    })
    fireEvent.change(screen.getByLabelText('Event date and time'), {
      target: { value: '2027-06-20T10:00' },
    })
    fireEvent.change(screen.getByLabelText('Ticket price (₹)'), {
      target: { value: '129.00' },
    })
    fireEvent.change(screen.getByLabelText('Available seats'), {
      target: { value: '80' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Save event' }))

    await waitFor(() => {
      expect(eventsApi.createEvent).toHaveBeenCalledWith(
        expect.objectContaining({
          event_code: 'DESIGN021',
          ticket_price: 12_900,
          available_seats: 80,
          event_datetime: new Date('2027-06-20T10:00').toISOString(),
        }),
      )
    })
  })

  it('adds seats to an existing event and refreshes the event list', async () => {
    vi.mocked(eventsApi.listEvents)
      .mockResolvedValueOnce([event])
      .mockResolvedValueOnce([{ ...event, available_seats: 100 }])

    render(<AdminPage />)

    expect(await screen.findByText('Design Forward')).toBeInTheDocument()
    fireEvent.change(
      screen.getByRole('spinbutton', { name: 'Add seats to Design Forward' }),
      {
      target: { value: '20' },
      },
    )
    fireEvent.click(
      screen.getByRole('button', { name: 'Add seats to Design Forward' }),
    )

    await waitFor(() => {
      expect(eventsApi.addEventSeats).toHaveBeenCalledWith(8, 20)
      expect(eventsApi.listEvents).toHaveBeenCalledTimes(2)
    })
  })

  it('updates and deletes an event with a confirmation step', async () => {
    vi.mocked(eventsApi.listEvents)
      .mockResolvedValueOnce([event])
      .mockResolvedValueOnce([{ ...event, name: 'Design Forward: Updated' }])
      .mockResolvedValueOnce([])

    render(<AdminPage />)

    expect(await screen.findByText('Design Forward')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Edit Design Forward' }))
    fireEvent.change(screen.getByLabelText('Event name'), {
      target: { value: 'Design Forward: Updated' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Save event' }))

    await waitFor(() => {
      expect(eventsApi.updateEvent).toHaveBeenCalledWith(
        8,
        expect.objectContaining({ name: 'Design Forward: Updated' }),
      )
    })

    fireEvent.click(
      await screen.findByRole('button', {
        name: 'Delete Design Forward: Updated',
      }),
    )
    expect(
      screen.getByRole('dialog', { name: 'Remove this event?' }),
    ).toBeInTheDocument()
    expect(eventsApi.deleteEvent).not.toHaveBeenCalled()

    fireEvent.click(screen.getByRole('button', { name: 'Delete event' }))

    await waitFor(() => {
      expect(eventsApi.deleteEvent).toHaveBeenCalledWith(8)
      expect(screen.getByText('Your next event starts here.')).toBeInTheDocument()
    })
  })

  it('keeps focus and typed values in create and edit event forms', async () => {
    const user = userEvent.setup()

    render(<AdminPage />)

    await user.click(await screen.findByRole('button', { name: 'Create event' }))

    const eventCode = screen.getByRole('textbox', { name: 'Event code' })
    await user.type(eventCode, 'CONTINUOUS')

    expect(eventCode).toHaveFocus()
    expect(eventCode).toHaveValue('CONTINUOUS')

    await user.click(screen.getByRole('button', { name: 'Close dialog' }))
    await user.click(screen.getByRole('button', { name: 'Edit Design Forward' }))

    const eventName = screen.getByRole('textbox', { name: 'Event name' })
    await user.clear(eventName)
    await user.type(eventName, 'Continuous edit')

    expect(eventName).toHaveFocus()
    expect(eventName).toHaveValue('Continuous edit')
  })
})
