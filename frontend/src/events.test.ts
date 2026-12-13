import { describe, expect, it } from 'vitest'
import { eventStatus, searchQuery } from './events'

const now = new Date('2027-01-01T12:00:00Z')

describe('eventStatus', () => {
  it('flags started and sold out events', () => {
    const later = '2027-01-02T00:00:00Z'
    expect(eventStatus({ starts_at: later, seats: 3 }, now)).toBe('open')
    expect(eventStatus({ starts_at: later, seats: 0 }, now)).toBe('sold-out')
    expect(eventStatus({ starts_at: '2027-01-01T12:00:00Z', seats: 3 }, now)).toBe('started')
  })
})

describe('searchQuery', () => {
  it('drops blank filters and converts rupees to paise', () => {
    expect(searchQuery({ name: ' rock ', venue: '', max_price: '500' })).toBe('name=rock&max_price=50000')
  })
})
