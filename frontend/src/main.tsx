
import { StrictMode, useCallback, useState } from 'react'
import { createRoot } from 'react-dom/client'
import AuthForm from './AuthForm'
import Dashboard from './Dashboard'
import MyBookings from './MyBookings'
import './index.css'

function App() {
  const [token, setToken] = useState(() => localStorage.getItem('token') ?? '')
  const [page, setPage] = useState<'events' | 'bookings'>('events')

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    setToken('')
    setPage('events')
  }, [])

  const login = (value: string) => {
    localStorage.setItem('token', value)
    setToken(value)
    setPage('events')
  }

  if (!token) return <AuthForm onToken={login} />

  return (
    <>
      <header className="flex flex-wrap items-center justify-between gap-4 border-b-4 border-brand px-5 py-3">
        <span className="font-display text-3xl">Front Row</span>

        <nav className="flex flex-wrap items-center gap-4">
          <button
            onClick={() => setPage('events')}
            className="underline"
          >
            Upcoming Events
          </button>

          <button
            onClick={() => setPage('bookings')}
            className="underline"
          >
            My Bookings
          </button>

          <button onClick={logout} className="underline">
            Log out
          </button>
        </nav>
      </header>

      {page === 'events' ? (
        <Dashboard token={token} onExpired={logout} />
      ) : (
        <MyBookings token={token} onExpired={logout} />
      )}
    </>
  )
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
