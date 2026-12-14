import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Solo el servidor de desarrollo traduce /api/salud a /salud del Copiloto.
export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8014',
        changeOrigin: true,
        rewrite: (ruta) => ruta.replace(/^\/api/, ''),
      },
    },
  },
})
