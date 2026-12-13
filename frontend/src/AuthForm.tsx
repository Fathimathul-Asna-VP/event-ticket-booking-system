import { useState, type FormEvent } from 'react'
import { api } from './api'

export default function AuthForm({ onToken }: { onToken: (token: string) => void }) {
  const [registering, setRegistering] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const { email, password, admin_code } = Object.fromEntries(new FormData(e.currentTarget))
    setBusy(true)
    setError('')
    try {
      if (registering) await api('/auth/register', undefined, { email, password, admin_code: admin_code || null })
      onToken((await api<{ token: string }>('/auth/login', undefined, { email, password })).token)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="mx-auto max-w-sm px-5 py-16">
      <h1 className="font-display text-7xl leading-[0.9]">Your seat is waiting.</h1>
      <form onSubmit={submit} className="mt-10 grid gap-4">
        <label>Email<input name="email" type="email" required className="field" /></label>
        <label>Password<input name="password" type="password" minLength={8} required className="field" /></label>
        {registering && <label>Admin code (optional, leave blank if you're booking tickets)<input name="admin_code" className="field" /></label>}
        {error && <p role="alert" className="text-brand">{error}</p>}
        <button disabled={busy} className="button">{registering ? 'Create account' : 'Log in'}</button>
      </form>
      <button onClick={() => { setRegistering(!registering); setError('') }} className="mt-5 underline">
        {registering ? 'I already have an account' : 'Create a new account'}
      </button>
    </main>
  )
}
