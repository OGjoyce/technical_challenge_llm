<!--
  SearchBar.vue
  -------------
  Componente de búsqueda en lenguaje natural.

  RESPONSABILIDAD:
  Este componente es SOLO de presentación + captura de input.
  No hace llamadas al backend directamente.
  Delega la lógica de búsqueda al store de Pinia (useSearchStore).

  PROPS:
  - Ninguna. Lee el estado directamente del store.

  EVENTOS EMITIDOS:
  - Ninguno. Escribe directamente en el store via submitSearch().

  ESTRUCTURA:
  - Input de texto donde el usuario escribe en lenguaje natural
  - Botón de buscar (o presionar Enter)
  - Chips de búsquedas rápidas predefinidas
  - Indicador visual de carga (spinner + animación)

  USO EN EL PADRE (App.vue):
  <SearchBar />
-->

<template>
  <!-- Contenedor principal del buscador -->
  <div class="w-full max-w-3xl mx-auto">

    <!-- ── Formulario de búsqueda ─────────────────────────────────────── -->
    <form
      @submit.prevent="handleSubmit"
      class="relative"
    >
      <!--
        Input principal de lenguaje natural.
        - v-model: vincula el valor del input con la variable local `inputValue`
        - :disabled: bloquea el input mientras el agente está procesando
        - @keydown.enter: permite enviar con Enter (sin Shift)
      -->
      <div class="relative flex items-center">
        <!-- Ícono de búsqueda (lupa) dentro del input -->
        <div class="absolute left-4 text-pb-slate pointer-events-none">
          <!-- SVG: ícono de lupa -->
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>

        <input
          v-model="inputValue"
          type="text"
          placeholder="¿Qué propiedad buscas? Ej: Casa de 3 habitaciones en Zona 10"
          :disabled="store.loading"
          class="
            w-full pl-12 pr-32 py-4 text-base
            bg-pb-white border-2 border-gray-200
            rounded-xl shadow-sm
            text-pb-dark placeholder-gray-400
            focus:outline-none focus:border-pb-blue focus:ring-2 focus:ring-pb-blue/20
            disabled:bg-gray-50 disabled:text-gray-400 disabled:cursor-not-allowed
            transition-all duration-200
          "
          aria-label="Buscar propiedades"
        />

        <!--
          Botón de búsqueda.
          - :disabled: deshabilitado durante la carga
          - Muestra spinner SVG cuando está cargando, ícono de flecha cuando no
          - La clase `animate-soft-pulse` aplica la animación definida en tailwind.config.js
        -->
        <button
          type="submit"
          :disabled="store.loading || !inputValue.trim()"
          class="
            absolute right-2
            btn-primary py-2 px-4 text-sm
            flex items-center gap-2
          "
          :class="{ 'animate-soft-pulse': store.loading }"
          aria-label="Buscar"
        >
          <!-- Spinner de carga (visible solo cuando loading = true) -->
          <svg
            v-if="store.loading"
            class="w-4 h-4 animate-spin"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
            <path class="opacity-75" fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
          </svg>

          <!-- Ícono de enviar (visible cuando NO está cargando) -->
          <svg
            v-else
            class="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M13 7l5 5m0 0l-5 5m5-5H6" />
          </svg>

          <!-- Texto del botón -->
          <span class="hidden sm:inline">
            {{ store.loading ? 'Buscando...' : 'Buscar' }}
          </span>
        </button>
      </div>
    </form>

    <!-- ── Chips de búsquedas rápidas ─────────────────────────────────── -->
    <!--
      Los chips son atajos predefinidos que al hacer clic completan el input
      y lanzan la búsqueda automáticamente. Son especialmente útiles para
      demostrar las capacidades del agente a nuevos usuarios.
    -->
    <div class="mt-3 flex flex-wrap gap-2 justify-center">
      <button
        v-for="chip in quickSearchChips"
        :key="chip.label"
        @click="handleChipClick(chip.query)"
        :disabled="store.loading"
        class="
          text-xs px-3 py-1.5 rounded-full
          bg-white border border-gray-200
          text-pb-slate hover:border-pb-blue hover:text-pb-blue
          hover:shadow-sm active:scale-95
          transition-all duration-150
          disabled:opacity-50 disabled:cursor-not-allowed
        "
      >
        {{ chip.label }}
      </button>
    </div>
  </div>
</template>

<script setup>
/**
 * Script del componente SearchBar.
 *
 * Usamos la Composition API de Vue 3 (<script setup>):
 * - Más conciso que Options API
 * - Mejor soporte de TypeScript
 * - Las variables definidas aquí son directamente accesibles en el template
 */

import { ref } from 'vue'
import { useSearchStore } from '../stores/search.js'

// ── Store de Pinia ──────────────────────────────────────────────────────────────
// useSearchStore() retorna la instancia del store.
// Podemos leer store.loading, store.results, etc. y llamar store.submitSearch()
const store = useSearchStore()

// ── Estado local del componente ────────────────────────────────────────────────
// inputValue es LOCAL a este componente — no necesita estar en el store global
// porque solo lo necesita la barra de búsqueda.
const inputValue = ref('')

// ── Chips de búsquedas rápidas predefinidas ────────────────────────────────────
// Cada chip tiene:
// - label: texto visible al usuario
// - query: texto que se envía al agente al hacer clic
const quickSearchChips = [
  { label: 'Casas en Zona 10',          query: 'Casas de 3 habitaciones en Zona 10' },
  { label: 'Departamentos económicos',  query: 'Departamentos de menos de Q1,200,000' },
  { label: 'Estadísticas generales',    query: '¿Cuáles son las estadísticas del catálogo?' },
  { label: 'Casas en Cayalá',           query: 'Casas disponibles en Cayalá' },
  { label: 'Precio promedio terrenos',  query: 'Precio promedio de terrenos en venta' },
  { label: 'Oficinas disponibles',      query: 'Oficinas disponibles en Zona 9 o Zona 10' },
]

// ── Manejadores de eventos ────────────────────────────────────────────────────

/**
 * handleSubmit
 * Llamado cuando el usuario presiona Enter o el botón Buscar.
 * Valida que el input no esté vacío antes de disparar la búsqueda.
 */
function handleSubmit() {
  if (!inputValue.value.trim()) return
  store.submitSearch(inputValue.value)
  // NO limpiamos el input después de buscar — el usuario puede ver su consulta
  // y modificarla fácilmente para refinar la búsqueda.
}

/**
 * handleChipClick
 * Llamado cuando el usuario hace clic en un chip de búsqueda rápida.
 * Carga la query predefinida en el input Y la envía automáticamente.
 *
 * @param {string} chipQuery - Query predefinida del chip
 */
function handleChipClick(chipQuery) {
  inputValue.value = chipQuery
  store.submitSearch(chipQuery)
}
</script>
