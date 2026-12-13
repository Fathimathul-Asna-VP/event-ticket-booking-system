import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Forward API calls to the backend, so no CORS setup is needed in development.
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
})
