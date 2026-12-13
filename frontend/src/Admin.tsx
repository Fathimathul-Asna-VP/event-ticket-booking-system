import { useState, type FormEvent } from 'react'
import { api, ApiError } from './api'
import type { EventItem } from './events'

type Props = { token: string; onExpired: () => void; onChanged: () => void }

/** Run an admin request, then reload the list or show why it failed. */
function useAction({ onExpired, onChanged }: Props) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function run(request: () => Promise<unknown>, done?: () => void) {
    setBusy(true)
    setError('')
    try {
      await request()
      done?.()
      onChanged()
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) onExpired()
      else setError((err as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return { error, busy, run }
}

/** datetime-local inputs need local time without a zone. */
function localInput(iso: string) {
  const date = new Date(iso)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

function EventForm({ event, close, ...props }: Props & { event?: EventItem; close: () => void }) {
  const { error, busy, run } = useAction(props)

  function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const v = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>
    const body = {
      code: v.code, name: v.name, venue: v.venue, category: v.category,
      starts_at: new Date(v.starts_at).toISOString(),
      price: Math.round(Number(v.price) * 100),
      // Seats are only set on creation, so an edit cannot undo recent bookings.
      ...(event ? {} : { seats: Number(v.seats) }),
    }
    run(() => event ? api(`/events/${event.id}`, props.token, body, 'PUT')
      : api('/events', props.token, body), close)
  }

  return (
    <form onSubmit={save} className="mt-3 grid grid-cols-2 gap-3 border border-neutral-700 p-4">
      <label>Code<input name="code" required defaultValue={event?.code} className="field" /></label>
      <label>Title<input name="name" required defaultValue={event?.name} className="field" /></label>
      <label>Location<input name="venue" required defaultValue={event?.venue} className="field" /></label>
      <label>Type
        <select name="category" defaultValue={event?.category} className="field">
          {['concert', 'conference', 'sports', 'theatre', 'other'].map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>
      <label>Starts at<input name="starts_at" type="datetime-local" required className="field"
        defaultValue={event && localInput(event.starts_at)} /></label>
      <label>Ticket price (₹)<input name="price" type="number" min="0" step="0.01" required className="field"
        defaultValue={event && event.price / 100} /></label>
      {!event && <label>Seats<input name="seats" type="number" min="0" step="1" required className="field" /></label>}
      {error && <p role="alert" className="col-span-2 text-brand">{error}</p>}
      <button disabled={busy} className="button">Save event</button>
      <button type="button" onClick={close} className="underline">Close</button>
    </form>
  )
}

export function CreateEvent(props: Props) {
  const [open, setOpen] = useState(false)
  if (!open) return <button onClick={() => setOpen(true)} className="button mt-4">Create event</button>
  return <EventForm {...props} close={() => setOpen(false)} />
}

export function EventControls({ event, ...props }: Props & { event: EventItem }) {
  const [editing, setEditing] = useState(false)
  const [seats, setSeats] = useState('')
  const { error, busy, run } = useAction(props)

  function addSeats(e: FormEvent) {
    e.preventDefault()
    run(() => api(`/events/${event.id}/add-seats`, props.token, { seats: Number(seats) }), () => setSeats(''))
  }

  function remove() {
    if (!window.confirm(`Delete "${event.name}"? All confirmed bookings will be refunded in full.`)) return
    run(() => api(`/events/${event.id}`, props.token, undefined, 'DELETE'))
  }

  return (
    <div className="mt-2">
      <form onSubmit={addSeats} className="flex flex-wrap items-end gap-3">
        <label>Extra seats<input type="number" min="1" step="1" required value={seats}
          onChange={(e) => setSeats(e.target.value)} className="field w-28" /></label>
        <button disabled={busy} className="button">Add seats</button>
        <button type="button" onClick={() => setEditing(true)} className="py-2 underline">Edit</button>
        <button type="button" disabled={busy} onClick={remove} className="py-2 underline">Delete</button>
      </form>
      {error && <p role="alert" className="text-brand">{error}</p>}
      {editing && <EventForm {...props} event={event} close={() => setEditing(false)} />}
    </div>
  )
}
