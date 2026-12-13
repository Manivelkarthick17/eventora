import { motion } from 'motion/react'
import { ArrowUpRight, CalendarDays, MapPin, Ticket } from 'lucide-react'

import type { Event } from '@/types'
import { eventHasStarted, formatDateTime, formatPrice } from '@/utils/format'

interface EventCardProps extends Event {
  onBook: (event: Event) => void
}

export function EventCard({ onBook, ...event }: EventCardProps) {
  const started = eventHasStarted(event.event_datetime)
  const soldOut = event.available_seats <= 0
  const categoryClass = event.category.toLowerCase().replace(/[^a-z0-9]+/g, '-')

  return (
    <motion.article
      className="event-card"
      animate={{ opacity: 1, y: 0 }}
      initial={{ opacity: 0, y: 12 }}
      transition={{ duration: 0.28 }}
    >
      <div className={`event-art event-art-${categoryClass}`}>
        <div className="event-art-topline">
          <span className="category-pill">{event.category}</span>
          <span className="event-code">{event.event_code}</span>
        </div>
        <div className="event-art-mark" aria-hidden="true">
          <Ticket size={42} strokeWidth={1.2} />
        </div>
        <span className="event-art-date">
          {new Date(event.event_datetime).toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'short',
            timeZone: 'Asia/Kolkata',
          })}
        </span>
      </div>

      <div className="event-card-content">
        <div className="event-card-heading">
          <h3>{event.name}</h3>
          <span className="event-price">{formatPrice(event.ticket_price)}</span>
        </div>
        <div className="event-meta">
          <span>
            <CalendarDays size={15} aria-hidden="true" />
            {formatDateTime(event.event_datetime)}
          </span>
          <span>
            <MapPin size={15} aria-hidden="true" />
            {event.venue}
          </span>
        </div>
        <div className="event-card-footer">
          <span className={`availability ${soldOut ? 'availability-empty' : ''}`}>
            {soldOut
              ? 'Sold out'
              : `${event.available_seats.toLocaleString('en-IN')} seats left`}
          </span>
          <button
            className="button button-small button-primary"
            disabled={soldOut || started}
            onClick={() => onBook(event)}
            type="button"
          >
            {soldOut ? 'Sold out' : started ? 'Event started' : 'Book tickets'}
            {!soldOut && !started && <ArrowUpRight size={15} aria-hidden="true" />}
          </button>
        </div>
      </div>
    </motion.article>
  )
}
