
import { useCallback, useEffect, useState } from 'react'
import { api, ApiError } from './api'

type Booking = {
  id: number
  event_id: number
  name: string
  venue: string
  starts_at: string
  tickets: number
  unit_price: number
  total: number
  booked_at: string
  status: string
  refund: number | null
  can_cancel: boolean
}

type RefundQuote = {
  fee: number
  refund: number
}

const rupees = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
})

export default function MyBookings({
  token,
  onExpired,
}: {
  token: string
  onExpired: () => void
}) {
  const [bookings, setBookings] = useState<Booking[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [quotes, setQuotes] = useState<Record<number, RefundQuote>>({})
  const [busy, setBusy] = useState<number | null>(null)
  const [message, setMessage] = useState('')

  const loadBookings = useCallback(async () => {
    try {
      const result = await api<Booking[]>('/bookings/me', token)
      setBookings(result)
      setError('')
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        onExpired()
      } else {
        setError((err as Error).message)
      }
    } finally {
      setLoading(false)
    }
  }, [token, onExpired])

  useEffect(() => {
    void loadBookings()
  }, [loadBookings])

  async function previewRefund(id: number) {
    setBusy(id)
    setMessage('')

    try {
      const quote = await api<RefundQuote>(
        `/bookings/${id}/refund-preview`,
        token,
      )
      setQuotes((previous) => ({ ...previous, [id]: quote }))
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        onExpired()
      } else {
        setMessage((err as Error).message)
      }
    } finally {
      setBusy(null)
    }
  }

  async function cancelBooking(id: number) {
    const quote = quotes[id]
    if (!quote) return

    const confirmed = window.confirm(
      `Cancel this booking? Your refund will be ${rupees.format(quote.refund / 100)}.`,
    )

    if (!confirmed) return

    setBusy(id)
    setMessage('')

    try {
      const result = await api<RefundQuote>(
        `/bookings/${id}/cancel`,
        token,
        {},
      )

      setMessage(
        `Booking cancelled. Refund: ${rupees.format(result.refund / 100)}.`,
      )

      setQuotes((previous) => {
        const updated = { ...previous }
        delete updated[id]
        return updated
      })

      await loadBookings()
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        onExpired()
      } else {
        setMessage((err as Error).message)
      }
    } finally {
      setBusy(null)
    }
  }

  return (
    <main className="mx-auto max-w-4xl p-5">
      <h1 className="mb-6 font-display text-4xl">My Bookings</h1>

      {loading && <p>Loading your bookings...</p>}

      {error && (
        <p role="alert" className="mb-4 text-red-600">
          {error}
        </p>
      )}

      {message && (
        <p role="status" className="mb-4 font-semibold">
          {message}
        </p>
      )}

      {!loading && !error && bookings.length === 0 && (
        <p>You haven't booked any tickets yet.</p>
      )}

      <div className="space-y-4">
        {bookings.map((booking) => {
          const date = new Date(booking.starts_at)
          const quote = quotes[booking.id]

          return (
            <article
              key={booking.id}
              className="border border-neutral-300 bg-white p-5 text-black"
            >
              <h2 className="font-display text-2xl">
                {booking.name}
              </h2>

              <p>{booking.venue}</p>
              <p>
                {date.toLocaleString('en-IN', {
                  dateStyle: 'medium',
                  timeStyle: 'short',
                })}
              </p>

              <div className="mt-3 space-y-1">
                <p>Booking ID: {booking.id}</p>
                <p>Tickets: {booking.tickets}</p>
                <p>Total paid: {rupees.format(booking.total / 100)}</p>
                <p className="capitalize">Status: {booking.status}</p>

                {booking.status === 'cancelled' &&
                  booking.refund !== null && (
                    <p>
                      Refund: {rupees.format(booking.refund / 100)}
                    </p>
                  )}
              </div>

              {booking.can_cancel && (
                <div className="mt-4">
                  {!quote ? (
                    <button
                      onClick={() => previewRefund(booking.id)}
                      disabled={busy === booking.id}
                      className="bg-brand px-4 py-2 font-semibold text-white disabled:opacity-50"
                    >
                      {busy === booking.id
                        ? 'Please wait...'
                        : 'Preview Refund'}
                    </button>
                  ) : (
                    <div className="space-y-3">
                      <p>Cancellation fee: {rupees.format(quote.fee / 100)}</p>
                      <p>Refund amount: {rupees.format(quote.refund / 100)}</p>

                      <button
                        onClick={() => cancelBooking(booking.id)}
                        disabled={busy === booking.id}
                        className="bg-red-700 px-4 py-2 font-semibold text-white disabled:opacity-50"
                      >
                        {busy === booking.id
                          ? 'Cancelling...'
                          : 'Cancel Booking'}
                      </button>
                    </div>
                  )}
                </div>
              )}
            </article>
          )
        })}
      </div>
    </main>
  )
}
