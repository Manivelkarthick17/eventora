import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { ArrowDown, ArrowUpRight, Search, SlidersHorizontal } from 'lucide-react'

import { listEvents, searchEvents } from '@/api/events'
import type { Event, EventFilters } from '@/types'
import { getApiErrorMessage } from '@/utils/api-error'
import { BookingDialog } from './BookingDialog'
import { EventCard } from './EventCard'

const emptyFilters = {
  name: '',
  venue: '',
  category: '',
  date_from: '',
  date_to: '',
  min_price: '',
  max_price: '',
}

export function EventsPage() {
  const [events, setEvents] = useState<Event[]>([])
  const [categories, setCategories] = useState<string[]>([])
  const [filters, setFilters] = useState(emptyFilters)
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [filterError, setFilterError] = useState('')
  const requestId = useRef(0)
  const activeFilters = useRef<EventFilters | undefined>(undefined)

  const loadEvents = useCallback(async (query?: EventFilters) => {
    const request = ++requestId.current
    activeFilters.current = query
    const hasFilters =
      query !== undefined &&
      Object.values(query).some((value) => value !== undefined && value !== '')

    setIsLoading(true)
    setError('')

    try {
      const results = hasFilters
        ? await searchEvents(query)
        : await listEvents()

      if (request === requestId.current) {
        setEvents(results)
        if (!hasFilters) {
          setCategories(
            [...new Set(results.map((event) => event.category))].sort(),
          )
        }
      }
    } catch (requestError) {
      if (request === requestId.current) {
        setError(getApiErrorMessage(requestError, 'Unable to load events'))
      }
    } finally {
      if (request === requestId.current) {
        setIsLoading(false)
      }
    }
  }, [])

  useEffect(() => {
    void loadEvents()
  }, [loadEvents])

  function applyFilters(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setFilterError('')

    if (filters.date_from && filters.date_to && filters.date_from > filters.date_to) {
      setFilterError('The start date must be on or before the end date.')
      return
    }

    const minRupees = filters.min_price.trim()
    const maxRupees = filters.max_price.trim()
    const minValue = minRupees ? Number(minRupees) : undefined
    const maxValue = maxRupees ? Number(maxRupees) : undefined

    if (
      (minValue !== undefined && (!Number.isFinite(minValue) || minValue < 0)) ||
      (maxValue !== undefined && (!Number.isFinite(maxValue) || maxValue < 0))
    ) {
      setFilterError('Enter a valid non-negative price.')
      return
    }

    if (
      minValue !== undefined &&
      maxValue !== undefined &&
      minValue > maxValue
    ) {
      setFilterError('Minimum price cannot exceed maximum price.')
      return
    }

    const query: EventFilters = {
      name: filters.name.trim() || undefined,
      venue: filters.venue.trim() || undefined,
      category: filters.category || undefined,
      date_from: filters.date_from || undefined,
      date_to: filters.date_to || undefined,
      min_price:
        minValue === undefined ? undefined : Math.round(minValue * 100),
      max_price:
        maxValue === undefined ? undefined : Math.round(maxValue * 100),
    }

    void loadEvents(query)
  }

  function clearFilters() {
    setFilters(emptyFilters)
    setFilterError('')
    void loadEvents()
  }

  async function refreshAfterBooking() {
    await loadEvents(activeFilters.current)
  }

  const featuredEvent = events[0]

  return (
    <main className="page-content events-page">
      <section className="discovery-hero">
        <div className="hero-copy">
          <span className="eyebrow"><span className="eyebrow-dot" /> THE CITY IS YOURS</span>
          <h1>
            Make room for
            <br />
            <span>something unforgettable.</span>
          </h1>
          <p>Experiences worth showing up for. Find your next story here.</p>
          <button
            className="hero-link"
            onClick={() =>
              document.getElementById('event-list')?.scrollIntoView({
                behavior: 'smooth',
              })
            }
            type="button"
          >
            Explore all events <ArrowDown size={16} />
          </button>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="hero-orbit hero-orbit-one" />
          <div className="hero-orbit hero-orbit-two" />
          <div className="hero-circle">
            <span>YOUR NEXT</span>
            <strong>big night</strong>
            <ArrowUpRight size={25} />
          </div>
          <span className="hero-coordinate">13° 04' N · CHENNAI</span>
        </div>
      </section>

      {featuredEvent && !isLoading && (
        <section className="featured-strip" aria-label="Featured event">
          <div className="featured-label">
            <span className="featured-star">✳</span>
            <span>THIS WEEK'S PICK</span>
          </div>
          <div className="featured-details">
            <strong>{featuredEvent.name}</strong>
            <span>{featuredEvent.venue}</span>
          </div>
          <button
            aria-label={`Book ${featuredEvent.name}`}
            className="featured-action"
            onClick={() => setSelectedEvent(featuredEvent)}
            type="button"
          >
            {formatFeatureDate(featuredEvent.event_datetime)}
            <ArrowUpRight size={17} />
          </button>
        </section>
      )}

      <section className="event-discovery" id="event-list">
        <div className="section-heading">
          <div>
            <span className="eyebrow muted-eyebrow">FIND YOUR NEXT EXPERIENCE</span>
            <h2>Events worth the plan.</h2>
          </div>
          <p>
            {events.length > 0
              ? `${events.length} ${events.length === 1 ? 'experience' : 'experiences'} to explore`
              : 'Curated for your calendar'}
          </p>
        </div>

        <form className="filter-panel" onSubmit={applyFilters}>
          <div className="filter-panel-heading">
            <span><SlidersHorizontal size={16} /> Filter events</span>
            <button className="text-button" onClick={clearFilters} type="button">
              Reset
            </button>
          </div>
          <div className="filter-grid">
            <label className="filter-field search-field">
              <span>Event name</span>
              <div className="field-with-icon">
                <Search size={16} aria-hidden="true" />
                <input
                  aria-label="Event name"
                  onChange={(change) =>
                    setFilters({ ...filters, name: change.target.value })
                  }
                  placeholder="Try live music"
                  value={filters.name}
                />
              </div>
            </label>
            <label className="filter-field">
              <span>Venue</span>
              <input
                aria-label="Venue"
                onChange={(change) =>
                  setFilters({ ...filters, venue: change.target.value })
                }
                placeholder="City or venue"
                value={filters.venue}
              />
            </label>
            <label className="filter-field">
              <span>Category</span>
              <select
                aria-label="Category"
                onChange={(change) =>
                  setFilters({ ...filters, category: change.target.value })
                }
                value={filters.category}
              >
                <option value="">All categories</option>
                {categories.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </label>
            <label className="filter-field">
              <span>From</span>
              <input
                aria-label="From"
                onChange={(change) =>
                  setFilters({ ...filters, date_from: change.target.value })
                }
                type="date"
                value={filters.date_from}
              />
            </label>
            <label className="filter-field">
              <span>To</span>
              <input
                aria-label="To"
                onChange={(change) =>
                  setFilters({ ...filters, date_to: change.target.value })
                }
                type="date"
                value={filters.date_to}
              />
            </label>
            <label className="filter-field">
              <span>Minimum price</span>
              <span className="rupee-input">
                ₹
                <input
                  aria-label="Minimum price"
                  min="0"
                  onChange={(change) =>
                    setFilters({ ...filters, min_price: change.target.value })
                  }
                  placeholder="0"
                  step="0.01"
                  type="number"
                  value={filters.min_price}
                />
              </span>
            </label>
            <label className="filter-field">
              <span>Maximum price</span>
              <span className="rupee-input">
                ₹
                <input
                  aria-label="Maximum price"
                  min="0"
                  onChange={(change) =>
                    setFilters({ ...filters, max_price: change.target.value })
                  }
                  placeholder="Any"
                  step="0.01"
                  type="number"
                  value={filters.max_price}
                />
              </span>
            </label>
            <button className="button button-dark filter-submit" type="submit">
              Show events <ArrowUpRight size={16} />
            </button>
          </div>
          {filterError && (
            <p className="form-error filter-error" role="alert">
              {filterError}
            </p>
          )}
        </form>

        {isLoading ? (
          <div aria-label="Loading events" className="events-grid">
            {[1, 2, 3].map((item) => (
              <div className="event-skeleton" key={item}>
                <div className="skeleton-art" />
                <div className="skeleton-line skeleton-line-wide" />
                <div className="skeleton-line" />
                <div className="skeleton-line skeleton-line-short" />
              </div>
            ))}
          </div>
        ) : error ? (
          <div className="state-panel error-panel" role="alert">
            <span className="state-symbol">!</span>
            <h3>We couldn't load the line-up.</h3>
            <p>{error}</p>
            <button className="button button-dark" onClick={() => void loadEvents()} type="button">
              Try again
            </button>
          </div>
        ) : events.length === 0 ? (
          <div className="state-panel">
            <span className="state-symbol">✳</span>
            <h3>
              {hasActiveFilters(filters)
                ? 'No events match these filters'
                : 'The calendar is taking a breather.'}
            </h3>
            <p>
              {hasActiveFilters(filters)
                ? 'Try widening your dates or adjusting the price range.'
                : 'Check back soon for experiences worth showing up for.'}
            </p>
            {hasActiveFilters(filters) && (
              <button className="text-button" onClick={clearFilters} type="button">
                Clear filters
              </button>
            )}
          </div>
        ) : (
          <div className="events-grid">
            {events.map((event) => (
              <EventCard
                key={event.id}
                {...event}
                onBook={setSelectedEvent}
              />
            ))}
          </div>
        )}
      </section>

      <BookingDialog
        event={selectedEvent}
        onBooked={refreshAfterBooking}
        onClose={() => setSelectedEvent(null)}
        open={selectedEvent !== null}
      />
    </main>
  )
}

function hasActiveFilters(filters: typeof emptyFilters): boolean {
  return Object.values(filters).some((value) => value !== '')
}

function formatFeatureDate(timestamp: string): string {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    timeZone: 'Asia/Kolkata',
  }).format(new Date(timestamp))
}
