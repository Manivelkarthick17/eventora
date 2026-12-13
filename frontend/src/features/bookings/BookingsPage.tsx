import { useCallback, useEffect, useState } from 'react'
import { CalendarDays, MapPin, Ticket } from 'lucide-react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { cancelBooking, listMyBookings } from '@/api/bookings'
import { ConfirmDialog } from '@/components/common/ConfirmDialog'
import type { BookingHistory } from '@/types'
import { getApiErrorMessage } from '@/utils/api-error'
import { eventHasStarted, formatDateTime, formatPrice } from '@/utils/format'

export function BookingsPage() {
  const [bookings, setBookings] = useState<BookingHistory[]>([])
  const [selectedBooking, setSelectedBooking] =
    useState<BookingHistory | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isCancelling, setIsCancelling] = useState(false)
  const [error, setError] = useState('')

  const loadBookings = useCallback(async () => {
    setIsLoading(true)
    setError('')

    try {
      setBookings(await listMyBookings())
    } catch (requestError) {
      setError(getApiErrorMessage(requestError, 'Unable to load your bookings'))
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadBookings()
  }, [loadBookings])

  async function confirmCancellation() {
    if (!selectedBooking) {
      return
    }

    setIsCancelling(true)

    try {
      await cancelBooking(selectedBooking.id)
      setSelectedBooking(null)
      toast.success('Booking cancelled and seats released')
      await loadBookings()
    } catch (requestError) {
      const message = getApiErrorMessage(
        requestError,
        'This booking could not be cancelled',
      )
      setError(message)
      toast.error(message)
    } finally {
      setIsCancelling(false)
    }
  }

  return (
    <main className="page-content bookings-page">
      <section className="page-title-block">
        <span className="eyebrow muted-eyebrow">YOUR PLANS, ALL IN ONE PLACE</span>
        <h1>My bookings<span>.</span></h1>
        <p>Every good story starts with a ticket.</p>
      </section>

      {isLoading ? (
        <div aria-label="Loading bookings" className="booking-list">
          {[1, 2].map((item) => (
            <div className="booking-skeleton" key={item} />
          ))}
        </div>
      ) : error && bookings.length === 0 ? (
        <div className="state-panel error-panel" role="alert">
          <span className="state-symbol">!</span>
          <h2>We couldn't load your bookings.</h2>
          <p>{error}</p>
          <button
            className="button button-dark"
            onClick={() => void loadBookings()}
            type="button"
          >
            Try again
          </button>
        </div>
      ) : bookings.length === 0 ? (
        <div className="state-panel booking-empty">
          <span className="state-symbol"><Ticket size={22} /></span>
          <h2>No plans on the calendar. Yet.</h2>
          <p>Find an experience that feels like you and make a night of it.</p>
          <Link className="button button-dark" to="/">
            Discover events
          </Link>
        </div>
      ) : (
        <div className="booking-list">
          {bookings.map((booking) => {
            const canCancel =
              booking.status === 'confirmed' &&
              !eventHasStarted(booking.event.event_datetime)

            return (
              <article className="booking-card" key={booking.id}>
                <div className="booking-card-art">
                  <span>{booking.event.category}</span>
                  <strong>
                    {new Date(booking.event.event_datetime).toLocaleDateString(
                      'en-IN',
                      {
                        day: '2-digit',
                        month: 'short',
                        timeZone: 'Asia/Kolkata',
                      },
                    )}
                  </strong>
                </div>
                <div className="booking-card-main">
                  <div className="booking-card-title">
                    <div>
                      <span className="booking-reference">
                        BOOKING #{String(booking.id).padStart(5, '0')}
                      </span>
                      <h2>{booking.event.name}</h2>
                    </div>
                    <span className={`status-pill status-${booking.status}`}>
                      {booking.status === 'confirmed' ? 'Confirmed' : 'Cancelled'}
                    </span>
                  </div>
                  <div className="booking-meta">
                    <span><CalendarDays size={15} />{formatDateTime(booking.event.event_datetime)}</span>
                    <span><MapPin size={15} />{booking.event.venue}</span>
                    <span><Ticket size={15} />{booking.ticket_count} {booking.ticket_count === 1 ? 'ticket' : 'tickets'}</span>
                  </div>
                  <div className="booking-card-footer">
                    <div>
                      <span className="booking-total-label">Total paid</span>
                      <strong>{formatPrice(booking.total_price)}</strong>
                      <span className="booked-at">
                        Booked {formatDateTime(booking.booked_at)}
                      </span>
                    </div>
                    {canCancel && (
                      <button
                        className="button button-outline-danger"
                        onClick={() => setSelectedBooking(booking)}
                        type="button"
                      >
                        Cancel booking
                      </button>
                    )}
                  </div>
                </div>
              </article>
            )
          })}
        </div>
      )}

      <ConfirmDialog
        confirmLabel="Confirm cancellation"
        description="Your tickets will be released back to the event. This can't be undone."
        onClose={() => setSelectedBooking(null)}
        onConfirm={() => void confirmCancellation()}
        open={selectedBooking !== null}
        pending={isCancelling}
        title="Cancel this booking?"
        destructive
      />
    </main>
  )
}
