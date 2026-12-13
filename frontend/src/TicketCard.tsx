
import { useState } from 'react'
import { eventStatus, type EventItem } from './events'
import { api, ApiError } from './api'

const rupees = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
})

export default function TicketCard({
  event,
  token,
  onExpired,
  onBooked,
}: {
  event: EventItem
  token: string
  onExpired: () => void
  onBooked: () => void
}) {
  const date = new Date(event.starts_at)
  const status = eventStatus(event)

  const [tickets, setTickets] = useState(1)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  async function bookTickets() {
    setLoading(true)
    setMessage('')

    try {
      const result = await api<{ booking_id: number }>(
        `/events/${event.id}/book`,
        token,
        { tickets },
      )

      setMessage(`Booking successful! Booking ID: ${result.booking_id}`)
      setTickets(1)
      onBooked()
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        onExpired()
      } else {
        setMessage((err as Error).message)
      }
    } finally {
      setLoading(false)
    }
  }

  const unavailable = status !== 'open' || event.seats === 0

  return (
    <article className={`flex bg-white text-black ${unavailable ? 'opacity-60' : ''}`}>
      <div className="grid w-24 shrink-0 place-content-center bg-brand text-center text-white">
        <span className="font-display text-5xl leading-none">
          {date.getDate()}
        </span>
        <span>
          {date.toLocaleString('en-IN', { month: 'short' })} {date.getFullYear()}
        </span>
      </div>

      <div className="perforation" aria-hidden="true" />

      <div className="min-w-0 flex-1 p-4">
        <h2 className="font-display text-3xl leading-none break-words">
          {event.name}
        </h2>

        <p className="mt-1">
          {event.venue}, {date.toLocaleTimeString('en-IN', {
            hour: 'numeric',
            minute: '2-digit',
          })}
        </p>

        <p className="text-neutral-600 capitalize">{event.category}</p>

        <div className="mt-3 flex flex-wrap items-baseline justify-between gap-2">
          <strong className="text-xl">
            {rupees.format(event.price / 100)}
          </strong>

          <span className={event.seats <= 5 ? 'font-semibold text-brand' : ''}>
            {status === 'started'
              ? 'Already started'
              : status === 'sold-out'
                ? 'Sold out'
                : `${event.seats} seats left`}
          </span>
        </div>

          <div className="mt-4 flex flex-wrap items-center gap-3">
            <label>
              Tickets:
              <input
                type="number"
                disabled={unavailable}
                min={1}
                max={event.seats}
                value={tickets}
                onChange={(e) => {
                  const value = Number(e.target.value)
                  setTickets(
                    Math.max(1, Math.min(event.seats, value || 1)),
                  )
                }}
                className="field ml-2 w-20"
              />
            </label>

            <button
              onClick={bookTickets}
              disabled={loading || unavailable}
              className="bg-brand px-5 py-2 font-semibold text-white disabled:opacity-50"
            >
              {status === 'started' ? 'Already started'
                : status === 'sold-out' ? 'Sold out'
                : loading ? 'Booking...' : 'Book Tickets'}
            </button>
          </div>

        {message && (
          <p role="status" className="mt-3 font-semibold">
            {message}
          </p>
        )}
      </div>
    </article>
  )
}
