/**
 * main.js
 * -------
 * Punto de entrada de la aplicación Vue 3.
 *
 * Aquí:
 * 1. Creamos la instancia de Vue con createApp()
 * 2. Registramos Pinia como gestor de estado global
 * 3. Importamos los estilos globales (Tailwind CSS)
 * 4. Montamos la app en el div#app del index.html
 */

import { createApp } from 'vue'
import { createPinia } from 'pinia'

// Estilos globales — Tailwind CSS (incluye las directivas @tailwind base/components/utilities)
import './style.css'

// Componente raíz de la aplicación
import App from './App.vue'

// ── Crear instancia de Vue ─────────────────────────────────────────────────────
const app = createApp(App)

// ── Registrar Pinia ────────────────────────────────────────────────────────────
// Pinia es el gestor de estado oficial de Vue 3.
// Al registrarlo aquí, queda disponible en TODOS los componentes via useStore()
const pinia = createPinia()
app.use(pinia)

// ── Montar en el DOM ───────────────────────────────────────────────────────────
// '#app' corresponde al <div id="app"> en index.html
app.mount('#app')
