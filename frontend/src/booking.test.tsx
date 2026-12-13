// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import Dashboard from './Dashboard'
import TicketCard from './TicketCard'

const event = { id: 1, code: 'E1', name: 'Show', venue: 'Hall', category: 'concert',
  starts_at: '2099-01-01T18:00:00Z', price: 50000, seats: 3 }

afterEach(() => { cleanup(); vi.unstubAllGlobals() })

it.each([
  [{ seats: 0 }, 'Sold out'],
  [{ starts_at: '2000-01-01T00:00:00Z' }, 'Already started'],
])('disables booking: %o', (change, label) => {
  render(<TicketCard event={{ ...event, ...change }} token="t" onExpired={() => {}} onBooked={() => {}} />)
  expect((screen.getByRole('button', { name: label }) as HTMLButtonElement).disabled).toBe(true)
})

it('reloads the seat count after booking', async () => {
  let seats = 3
  vi.stubGlobal('fetch', vi.fn(async (_url: string, init?: RequestInit) => {
    if (init?.method !== 'POST') return new Response(JSON.stringify([{ ...event, seats }]))
    seats = 2
    return new Response(JSON.stringify({ booking_id: 7 }), { status: 201 })
  }))
  render(<Dashboard token="t" onExpired={() => {}} />)
  fireEvent.click(await screen.findByRole('button', { name: 'Book Tickets' }))
  expect(await screen.findByText('2 seats left')).toBeTruthy()
})
