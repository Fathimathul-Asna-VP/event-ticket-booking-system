import { useEffect, useState } from 'react'
import { api, ApiError } from './api'
import { searchQuery, type EventItem, type Filters } from './events'
import { CreateEvent, EventControls } from './Admin'
import TicketCard from './TicketCard'

const FIELDS = [
  ['name', 'Event name', 'text'], ['venue', 'Venue', 'text'],
  ['date_from', 'From date', 'date'], ['date_to', 'To date', 'date'],
  ['min_price', 'Min price (₹)', 'number'], ['max_price', 'Max price (₹)', 'number'],
]

/** Only decides what to show; the server enforces admin access. */
function isAdmin(token: string) {
  try {
    return JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).admin === true
  } catch {
    return false
  }
}

export default function Dashboard({ token, onExpired }: { token: string; onExpired: () => void }) {
  const [filters, setFilters] = useState<Filters>({})
  const [events, setEvents] = useState<EventItem[] | null>(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const query = searchQuery(filters)
  const admin = isAdmin(token)
  const adminProps = { token, onExpired, onChanged: () => setReload((n) => n + 1) }

  useEffect(() => {
    let stale = false
    // Wait for a pause in typing before asking the server.
    const timer = setTimeout(async () => {
      try {
        const found = await api<EventItem[]>(`/events/search?${query}`, token)
        if (!stale) { setEvents(found); setError('') }
      } catch (err) {
        if (stale) return
        if (err instanceof ApiError && err.status === 401) onExpired()
        else setError((err as Error).message)
      }
    }, 300)
    return () => { stale = true; clearTimeout(timer) }
  }, [query, token, onExpired, reload])

  const set = (key: string, value: string) => setFilters((f) => ({ ...f, [key]: value }))

  return (
    <main className="mx-auto max-w-5xl px-5 py-8">
      <h1 className="font-display text-6xl">Upcoming events</h1>
      {admin && <CreateEvent {...adminProps} />}
      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        {FIELDS.map(([key, label, type]) => (
          <label key={key}>{label}
            <input type={type} min={type === 'number' ? 0 : undefined} className="field"
              value={filters[key] ?? ''} onChange={(e) => set(key, e.target.value)} />
          </label>
        ))}
        <label>Category
          <select className="field" value={filters.category ?? ''} onChange={(e) => set('category', e.target.value)}>
            <option value="">All</option>
            {['concert', 'conference', 'sports', 'theatre', 'other'].map((c) => <option key={c}>{c}</option>)}
          </select>
        </label>
        <button className="self-end py-2 underline" onClick={() => setFilters({})}>Clear filters</button>
      </div>
      {error && <p role="alert" className="mt-6 text-brand">{error}</p>}
      {!events && !error && <p className="mt-8">Loading events…</p>}
      {events?.length === 0 && <p className="mt-8">No events match. Clear the filters to see everything.</p>}
      <div className="mt-8 grid gap-5 md:grid-cols-2">
        {events?.map((event) => (
  <div key={event.id}>
  <TicketCard
    event={event}
    token={token}
    onExpired={onExpired}
    onBooked={() => setReload((n) => n + 1)}
  />
  {admin && <EventControls event={event} {...adminProps} />}
  </div>
))}
      </div>
    </main>
  )
}
