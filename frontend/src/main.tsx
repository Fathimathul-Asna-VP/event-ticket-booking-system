import { StrictMode, useCallback, useState } from 'react'
import { createRoot } from 'react-dom/client'
import AuthForm from './AuthForm'
import Dashboard from './Dashboard'
import './index.css'

function App() {
  const [token, setToken] = useState(() => localStorage.getItem('token') ?? '')
  const logout = useCallback(() => { localStorage.removeItem('token'); setToken('') }, [])
  const login = (value: string) => { localStorage.setItem('token', value); setToken(value) }

  if (!token) return <AuthForm onToken={login} />
  return (
    <>
      <header className="flex justify-between border-b-4 border-brand px-5 py-3">
        <span className="font-display text-3xl">Front Row</span>
        <button onClick={logout} className="underline">Log out</button>
      </header>
      <Dashboard token={token} onExpired={logout} />
    </>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
