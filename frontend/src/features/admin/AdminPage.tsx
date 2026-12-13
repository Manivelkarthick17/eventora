import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { CalendarDays, Pencil, Plus, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import {
  addEventSeats,
  createEvent,
  deleteEvent,
  listEvents,
  updateEvent,
} from '@/api/events'
import { ConfirmDialog } from '@/components/common/ConfirmDialog'
import { Dialog } from '@/components/common/Dialog'
import type { Event, EventInput } from '@/types'
import { getApiErrorMessage } from '@/utils/api-error'
import { formatDateTime, formatPrice } from '@/utils/format'

interface EventFormValues {
  event_code: string
  name: string
  venue: string
  category: string
  event_datetime: string
  ticket_price: string
  available_seats: string
}

const blankEvent: EventFormValues = {
  event_code: '',
  name: '',
  venue: '',
  category: '',
  event_datetime: '',
  ticket_price: '',
  available_seats: '',
}

export function AdminPage() {
  const [events, setEvents] = useState<Event[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [pageError, setPageError] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [formValues, setFormValues] = useState(blankEvent)
  const [editingEvent, setEditingEvent] = useState<Event | null>(null)
  const [formError, setFormError] = useState('')
  const [formPending, setFormPending] = useState(false)
  const [seatQuantities, setSeatQuantities] = useState<Record<number, string>>({})
  const [seatPendingId, setSeatPendingId] = useState<number | null>(null)
  const [deleteTarget, setDeleteTarget] = useState<Event | null>(null)
  const [deletePending, setDeletePending] = useState(false)

  const loadEvents = useCallback(async () => {
    setIsLoading(true)
    setPageError('')

    try {
      setEvents(await listEvents())
    } catch (requestError) {
      setPageError(getApiErrorMessage(requestError, 'Unable to load events'))
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadEvents()
  }, [loadEvents])

  function openCreateForm() {
    setEditingEvent(null)
    setFormValues(blankEvent)
    setFormError('')
    setFormOpen(true)
  }

  function openEditForm(event: Event) {
    setEditingEvent(event)
    setFormValues({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_datetime: toLocalDateTime(event.event_datetime),
      ticket_price: (event.ticket_price / 100).toFixed(2),
      available_seats: String(event.available_seats),
    })
    setFormError('')
    setFormOpen(true)
  }

  async function submitEvent(eventObject: FormEvent<HTMLFormElement>) {
    eventObject.preventDefault()
    setFormError('')

    const ticketPrice = Number(formValues.ticket_price)
    const availableSeats = Number(formValues.available_seats)
    const date = new Date(formValues.event_datetime)

    if (!Number.isFinite(ticketPrice) || ticketPrice < 0) {
      setFormError('Enter a valid non-negative ticket price.')
      return
    }

    if (!Number.isSafeInteger(ticketPrice * 100)) {
      setFormError('Ticket price is above the supported amount.')
      return
    }

    if (
      !Number.isSafeInteger(availableSeats) ||
      availableSeats < 0
    ) {
      setFormError('Available seats must be a whole number of zero or more.')
      return
    }

    if (Number.isNaN(date.getTime())) {
      setFormError('Choose a valid event date and time.')
      return
    }

    if (date.getTime() <= Date.now()) {
      setFormError('Event date and time must be in the future.')
      return
    }

    const input: EventInput = {
      event_code: formValues.event_code.trim(),
      name: formValues.name.trim(),
      venue: formValues.venue.trim(),
      category: formValues.category.trim(),
      event_datetime: date.toISOString(),
      ticket_price: Math.round(ticketPrice * 100),
      available_seats: availableSeats,
    }

    setFormPending(true)

    try {
      if (editingEvent) {
        await updateEvent(editingEvent.id, input)
        toast.success('Event details updated')
      } else {
        await createEvent(input)
        toast.success('Event added to the lineup')
      }

      setFormOpen(false)
      await loadEvents()
    } catch (requestError) {
      setFormError(
        getApiErrorMessage(requestError, 'Event details could not be saved'),
      )
    } finally {
      setFormPending(false)
    }
  }

  async function submitAdditionalSeats(
    eventId: number,
    eventName: string,
  ) {
    const seats = Number(seatQuantities[eventId])

    if (!Number.isSafeInteger(seats) || seats <= 0) {
      toast.error('Enter a positive whole number of seats')
      return
    }

    setSeatPendingId(eventId)

    try {
      await addEventSeats(eventId, seats)
      toast.success(`${seats} seats added to ${eventName}`)
      setSeatQuantities((current) => ({ ...current, [eventId]: '' }))
      await loadEvents()
    } catch (requestError) {
      toast.error(getApiErrorMessage(requestError, 'Seats could not be added'))
    } finally {
      setSeatPendingId(null)
    }
  }

  async function confirmDelete() {
    if (!deleteTarget) {
      return
    }

    setDeletePending(true)

    try {
      await deleteEvent(deleteTarget.id)
      toast.success('Event removed from the lineup')
      setDeleteTarget(null)
      await loadEvents()
    } catch (requestError) {
      toast.error(
        getApiErrorMessage(requestError, 'Event could not be deleted'),
      )
    } finally {
      setDeletePending(false)
    }
  }

  function updateField(field: keyof EventFormValues, value: string) {
    setFormValues((current) => ({ ...current, [field]: value }))
  }

  return (
    <main className="page-content admin-page">
      <section className="page-title-block admin-title-block">
        <div>
          <span className="eyebrow muted-eyebrow">EVENTORA CONTROL ROOM</span>
          <h1>Make it happen<span>.</span></h1>
          <p>Keep the lineup fresh and the good seats ready.</p>
        </div>
        <button className="button button-dark" onClick={openCreateForm} type="button">
          <Plus size={17} /> Create event
        </button>
      </section>

      <section className="admin-summary">
        <div>
          <span>UPCOMING EVENTS</span>
          <strong>{isLoading ? '—' : events.length}</strong>
        </div>
        <div>
          <span>SEATS IN THE LINEUP</span>
          <strong>
            {isLoading
              ? '—'
              : events
                  .reduce((total, event) => total + event.available_seats, 0)
                  .toLocaleString('en-IN')}
          </strong>
        </div>
        <div className="admin-summary-note">
          <CalendarDays size={18} />
          <span>Events start in your local time and are stored as UTC.</span>
        </div>
      </section>

      <section className="admin-event-section">
        <div className="section-heading">
          <div>
            <span className="eyebrow muted-eyebrow">YOUR LIVE LINEUP</span>
            <h2>Manage events</h2>
          </div>
          <span className="admin-count">{events.length} active</span>
        </div>

        {isLoading ? (
          <div aria-label="Loading events" className="admin-list-skeleton" />
        ) : pageError ? (
          <div className="state-panel error-panel" role="alert">
            <h3>Event management is unavailable.</h3>
            <p>{pageError}</p>
            <button
              className="button button-dark"
              onClick={() => void loadEvents()}
              type="button"
            >
              Try again
            </button>
          </div>
        ) : events.length === 0 ? (
          <div className="state-panel">
            <span className="state-symbol"><Plus size={20} /></span>
            <h3>Your next event starts here.</h3>
            <p>Create the first experience for the Eventora community.</p>
            <button className="button button-dark" onClick={openCreateForm} type="button">
              Create event
            </button>
          </div>
        ) : (
          <div className="admin-event-list">
            {events.map((event) => (
              <article className="admin-event-row" key={event.id}>
                <div className="admin-event-identity">
                  <span className="admin-event-icon"><CalendarDays size={18} /></span>
                  <div>
                    <span className="booking-reference">
                      {event.event_code} · {event.category}
                    </span>
                    <h3>{event.name}</h3>
                    <p>{formatDateTime(event.event_datetime)} · {event.venue}</p>
                  </div>
                </div>
                <div className="admin-event-inventory">
                  <strong>{event.available_seats.toLocaleString('en-IN')}</strong>
                  <span>seats · {formatPrice(event.ticket_price)}</span>
                </div>
                <div className="admin-seat-form">
                  <label htmlFor={`seat-count-${event.id}`}>Add seats</label>
                  <input
                    aria-label={`Add seats to ${event.name}`}
                    id={`seat-count-${event.id}`}
                    min="1"
                    onChange={(change) =>
                      setSeatQuantities((current) => ({
                        ...current,
                        [event.id]: change.target.value,
                      }))
                    }
                    placeholder="Qty"
                    type="number"
                    value={seatQuantities[event.id] ?? ''}
                  />
                  <button
                    aria-label={`Add seats to ${event.name}`}
                    className="icon-button"
                    disabled={seatPendingId === event.id}
                    onClick={() => void submitAdditionalSeats(event.id, event.name)}
                    type="button"
                  >
                    <Plus size={17} />
                  </button>
                </div>
                <div className="admin-event-actions">
                  <button
                    aria-label={`Edit ${event.name}`}
                    className="icon-button"
                    onClick={() => openEditForm(event)}
                    type="button"
                  >
                    <Pencil size={16} />
                  </button>
                  <button
                    aria-label={`Delete ${event.name}`}
                    className="icon-button icon-button-danger"
                    onClick={() => setDeleteTarget(event)}
                    type="button"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <Dialog
        className="event-form-dialog"
        onClose={() => setFormOpen(false)}
        open={formOpen}
        title={editingEvent ? 'Edit event details' : 'Create a new event'}
      >
        <form className="event-form" onSubmit={submitEvent}>
          <label className="form-field">
            <span>Event code</span>
            <input
              aria-label="Event code"
              maxLength={50}
              onChange={(change) => updateField('event_code', change.target.value)}
              required
              value={formValues.event_code}
            />
          </label>
          <label className="form-field">
            <span>Event name</span>
            <input
              aria-label="Event name"
              maxLength={150}
              onChange={(change) => updateField('name', change.target.value)}
              required
              value={formValues.name}
            />
          </label>
          <div className="form-row">
            <label className="form-field">
              <span>Venue</span>
              <input
                aria-label="Venue"
                maxLength={200}
                onChange={(change) => updateField('venue', change.target.value)}
                required
                value={formValues.venue}
              />
            </label>
            <label className="form-field">
              <span>Category</span>
              <input
                aria-label="Category"
                maxLength={100}
                onChange={(change) => updateField('category', change.target.value)}
                required
                value={formValues.category}
              />
            </label>
          </div>
          <label className="form-field">
            <span>Event date and time</span>
            <input
              aria-label="Event date and time"
              min={toLocalDateTime(new Date().toISOString())}
              onChange={(change) =>
                updateField('event_datetime', change.target.value)
              }
              required
              type="datetime-local"
              value={formValues.event_datetime}
            />
          </label>
          <div className="form-row">
            <label className="form-field">
              <span>Ticket price (₹)</span>
              <input
                aria-label="Ticket price (₹)"
                min="0"
                onChange={(change) =>
                  updateField('ticket_price', change.target.value)
                }
                required
                step="0.01"
                type="number"
                value={formValues.ticket_price}
              />
            </label>
            <label className="form-field">
              <span>Available seats</span>
              <input
                aria-label="Available seats"
                min="0"
                onChange={(change) =>
                  updateField('available_seats', change.target.value)
                }
                required
                step="1"
                type="number"
                value={formValues.available_seats}
              />
            </label>
          </div>
          {formError && <p className="form-error" role="alert">{formError}</p>}
          <div className="dialog-actions">
            <button
              className="button button-secondary"
              onClick={() => setFormOpen(false)}
              type="button"
            >
              Cancel
            </button>
            <button className="button button-dark" disabled={formPending} type="submit">
              {formPending ? 'Saving…' : 'Save event'}
            </button>
          </div>
        </form>
      </Dialog>

      <ConfirmDialog
        confirmLabel="Delete event"
        description="This event will be removed from discovery. Events with confirmed bookings cannot be deleted."
        onClose={() => setDeleteTarget(null)}
        onConfirm={() => void confirmDelete()}
        open={deleteTarget !== null}
        pending={deletePending}
        title="Remove this event?"
        destructive
      />
    </main>
  )
}

function toLocalDateTime(timestamp: string): string {
  const date = new Date(timestamp)
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60_000)
  return localDate.toISOString().slice(0, 16)
}
