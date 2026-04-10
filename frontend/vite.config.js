/**
 * vite.config.js
 * --------------
 * Configuración de Vite para el frontend Vue 3 de Palo Blanco.
 *
 * PROXY DE DESARROLLO (server.proxy):
 *   En modo "npm run dev" (local), Vite actúa como proxy inverso:
 *   - /api/*    → http://localhost:8000  (backend FastAPI local)
 *   - /images/* → http://localhost:8000  (imágenes servidas por FastAPI)
 *   Esto evita problemas CORS durante el desarrollo sin necesidad de nginx.
 *
 * PROXY EN CONTENEDOR (preview.proxy):
 *   Cuando se corre "npm run preview" dentro del contenedor Docker, Vite sirve
 *   el build de producción Y aplica el mismo proxy, pero apuntando al servicio
 *   "backend" por su nombre de red Docker (palo-blanco-net).
 *   El nombre "backend" funciona porque ambos contenedores comparten la red
 *   "palo-blanco-net" definida en docker-compose.yml.
 */

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  // Plugin oficial de Vue 3 para Vite
  plugins: [vue()],

  // ── Proxy para desarrollo local (npm run dev) ──────────────────────────────
  server: {
    port: 5173,  // Puerto del servidor de desarrollo local
    proxy: {
      // Redirige /api/* → backend FastAPI en localhost
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,  // Cambia el header Host para evitar rechazos del servidor
      },
      // Redirige /images/* → backend FastAPI (sirve las fotos de propiedades)
      '/images': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },

  // ── Proxy para contenedor Docker (npm run preview) ─────────────────────────
  preview: {
    host: '0.0.0.0',  // Escucha en todas las interfaces del contenedor
    port: 8080,        // Puerto expuesto en docker-compose.yml
    proxy: {
      // "backend" es el nombre del servicio en docker-compose.yml.
      // Docker resuelve "backend" → IP del contenedor FastAPI dentro de palo-blanco-net
      '/api': {
        target: 'http://backend:8000',
        changeOrigin: true,
      },
      '/images': {
        target: 'http://backend:8000',
        changeOrigin: true,
      },
    },
  },
})
