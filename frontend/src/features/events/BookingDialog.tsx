import { useEffect, useState, type FormEvent } from 'react'
import { toast } from 'sonner'

import { bookEvent } from '@/api/events'
import { Dialog } from '@/components/common/Dialog'
import type { Event } from '@/types'
import { getApiErrorMessage } from '@/utils/api-error'
import { eventHasStarted, formatPrice } from '@/utils/format'

interface BookingDialogProps {
  event: Event | null
  open: boolean
  onClose: () => void
  onBooked: () => void | Promise<void>
}

export function BookingDialog({
  event,
  open,
  onClose,
  onBooked,
}: BookingDialogProps) {
  const [quantity, setQuantity] = useState('1')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (open) {
      setQuantity('1')
      setError('')
    }
  }, [event, open])

  if (!event) {
    return null
  }

  const bookingEvent: Event = event
  const parsedQuantity = Number(quantity)
  const validQuantity =
    Number.isSafeInteger(parsedQuantity) &&
    parsedQuantity > 0 &&
    parsedQuantity <= bookingEvent.available_seats
  const totalPricePaise = bookingEvent.ticket_price * parsedQuantity
  const validTotal = Number.isSafeInteger(totalPricePaise)
  const started = eventHasStarted(bookingEvent.event_datetime)
  const unavailable = started || bookingEvent.available_seats <= 0

  async function submitBooking(eventObject: FormEvent<HTMLFormElement>) {
    eventObject.preventDefault()

    if (!validQuantity || unavailable) {
      return
    }

    setPending(true)
    setError('')

    try {
      await bookEvent(bookingEvent.id, parsedQuantity)
      toast.success('Your tickets are confirmed')
      await onBooked()
      onClose()
    } catch (bookingError) {
      setError(getApiErrorMessage(bookingError, 'Booking could not be completed'))
    } finally {
      setPending(false)
    }
  }

  return (
    <Dialog
      open={open}
      title="Make it yours"
      onClose={onClose}
      className="booking-dialog"
    >
      <p className="dialog-eyebrow">{bookingEvent.category}</p>
      <h3 className="booking-event-title">{bookingEvent.name}</h3>
      <p className="dialog-copy">
        {bookingEvent.venue} · {bookingEvent.available_seats.toLocaleString('en-IN')} seats
        available
      </p>

      <form className="booking-form" onSubmit={submitBooking}>
        <label className="field-label" htmlFor="ticket-quantity">
          Ticket quantity
        </label>
        <div className="quantity-control">
          <button
            aria-label="Decrease ticket quantity"
            disabled={parsedQuantity <= 1}
            onClick={() =>
              setQuantity(String(Math.max(1, parsedQuantity - 1)))
            }
            type="button"
          >
            −
          </button>
          <input
            id="ticket-quantity"
            max={bookingEvent.available_seats}
            min={1}
            onChange={(change) => setQuantity(change.target.value)}
            type="number"
            value={quantity}
          />
          <button
            aria-label="Increase ticket quantity"
            disabled={parsedQuantity >= bookingEvent.available_seats}
            onClick={() =>
              setQuantity(
                String(
                  Math.min(bookingEvent.available_seats, parsedQuantity + 1),
                ),
              )
            }
            type="button"
          >
            +
          </button>
        </div>

        <div className="booking-total">
          <span>Total, including all tickets</span>
          <strong>
            {formatPrice(validQuantity && validTotal ? totalPricePaise : 0)}
          </strong>
        </div>

        {validQuantity && !validTotal && (
          <p className="form-error" role="alert">
            This booking total exceeds the supported amount.
          </p>
        )}

        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}

        {unavailable && (
          <p className="form-error" role="alert">
            {started ? 'This event has already started.' : 'This event is sold out.'}
          </p>
        )}

        <button
          className="button button-primary button-full"
          disabled={pending || !validQuantity || !validTotal || unavailable}
          type="submit"
        >
          {pending ? 'Confirming…' : 'Confirm booking'}
        </button>
      </form>
    </Dialog>
  )
}
