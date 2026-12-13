// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import Dashboard from './Dashboard'

const event = { id: 1, code: 'E1', name: 'Show', venue: 'Hall', category: 'concert',
  starts_at: '2099-01-01T18:00:00Z', price: 50000, seats: 3 }
const token = (admin: boolean) => `x.${btoa(JSON.stringify({ admin }))}.y`
const fetchMock = vi.fn(async (_url: string, init?: RequestInit) =>
  new Response(JSON.stringify(init?.method === 'GET' ? [event] : { id: 1 })))
const sent = (method: string) => fetchMock.mock.calls.filter(([, init]) => init?.method === method)
const type = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } })

beforeEach(() => { fetchMock.mockClear(); vi.stubGlobal('fetch', fetchMock) })
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

async function show(admin = true) {
  render(<Dashboard token={token(admin)} onExpired={() => {}} />)
  await screen.findByText('3 seats left')
}

it('hides admin controls from customers', async () => {
  await show(false)
  expect(screen.queryByRole('button', { name: 'Create event' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Delete' })).toBeNull()
})

it('creates an event with the price in paise', async () => {
  await show()
  fireEvent.click(screen.getByRole('button', { name: 'Create event' }))
  type('Code', 'E2'); type('Title', 'Gala'); type('Location', 'Arena')
  type('Starts at', '2099-02-01T19:00'); type('Ticket price (₹)', '250'); type('Seats', '40')
  fireEvent.click(screen.getByRole('button', { name: 'Save event' }))
  await waitFor(() => expect(sent('POST')).toHaveLength(1))
  expect(JSON.parse(String(sent('POST')[0][1]?.body))).toMatchObject(
    { code: 'E2', name: 'Gala', venue: 'Arena', price: 25000, seats: 40 })
})

it('edits an event without overwriting its seat count', async () => {
  await show()
  fireEvent.click(screen.getByRole('button', { name: 'Edit' }))
  type('Title', 'New name')
  fireEvent.click(screen.getByRole('button', { name: 'Save event' }))
  await waitFor(() => expect(sent('PUT')).toHaveLength(1))
  const body = JSON.parse(String(sent('PUT')[0][1]?.body))
  expect(body.name).toBe('New name')
  expect(body).not.toHaveProperty('seats')
})

it('adds seats', async () => {
  await show()
  type('Extra seats', '50')
  fireEvent.click(screen.getByRole('button', { name: 'Add seats' }))
  await waitFor(() => expect(sent('POST')[0]?.[0]).toBe('/api/events/1/add-seats'))
})

it('deletes only after the refund warning is accepted', async () => {
  const confirm = vi.fn().mockReturnValueOnce(false).mockReturnValue(true)
  vi.stubGlobal('confirm', confirm)
  await show()
  const remove = screen.getByRole('button', { name: 'Delete' })
  fireEvent.click(remove)
  expect(sent('DELETE')).toHaveLength(0)
  expect(confirm.mock.calls[0][0]).toContain('refunded in full')
  fireEvent.click(remove)
  await waitFor(() => expect(sent('DELETE')).toHaveLength(1))
})
