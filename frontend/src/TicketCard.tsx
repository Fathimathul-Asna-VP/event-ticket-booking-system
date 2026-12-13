import { eventStatus, type EventItem } from './events'

const rupees = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

/** An event drawn as a ticket: red date stub, perforation, then details. */
export default function TicketCard({ event }: { event: EventItem }) {
  const date = new Date(event.starts_at)
  const status = eventStatus(event)
  return (
    <article className={`flex bg-white text-black ${status === 'open' ? '' : 'opacity-60'}`}>
      <div className="grid w-24 shrink-0 place-content-center bg-brand text-center text-white">
        <span className="font-display text-5xl leading-none">{date.getDate()}</span>
        <span>{date.toLocaleString('en-IN', { month: 'short' })} {date.getFullYear()}</span>
      </div>
      <div className="perforation" aria-hidden="true" />
      <div className="min-w-0 flex-1 p-4">
        <h2 className="font-display text-3xl leading-none break-words">{event.name}</h2>
        <p className="mt-1">{event.venue}, {date.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit' })}</p>
        <p className="text-neutral-600 capitalize">{event.category}</p>
        <div className="mt-3 flex flex-wrap items-baseline justify-between gap-2">
          <strong className="text-xl">{rupees.format(event.price / 100)}</strong>
          <span className={event.seats <= 5 ? 'font-semibold text-brand' : ''}>
            {status === 'started' ? 'Already started' : status === 'sold-out' ? 'Sold out' : `${event.seats} seats left`}
          </span>
        </div>
      </div>
    </article>
  )
}
