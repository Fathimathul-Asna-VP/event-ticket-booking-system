export type EventItem = {
  id: number; code: string; name: string; venue: string
  category: string; starts_at: string; price: number; seats: number
}
export type Filters = Record<string, string>

export function eventStatus(event: Pick<EventItem, 'starts_at' | 'seats'>, now = new Date()) {
  if (new Date(event.starts_at) <= now) return 'started'
  return event.seats === 0 ? 'sold-out' : 'open'
}

/** Turn form values into the API's query string. Prices are typed in rupees, sent in paise. */
export function searchQuery(filters: Filters): string {
  const params = new URLSearchParams()
  for (const [key, raw] of Object.entries(filters)) {
    let value = raw.trim()
    if (!value) continue
    if (key.endsWith('price')) value = String(Math.round(Number(value) * 100))
    if (key === 'date_from') value = new Date(`${value}T00:00:00`).toISOString()
    if (key === 'date_to') value = new Date(`${value}T23:59:59`).toISOString()
    params.set(key, value)
  }
  return params.toString()
}
