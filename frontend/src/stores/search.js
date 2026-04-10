/**
 * stores/search.js
 * ----------------
 * Store de Pinia para gestión del estado de búsqueda de propiedades.
 *
 * ¿Qué es Pinia?
 * Pinia es el gestor de estado oficial de Vue 3. Funciona como una "tienda"
 * centralizada donde múltiples componentes pueden leer y modificar el mismo
 * estado sin necesidad de pasar props entre padres e hijos.
 *
 * Estado que maneja este store:
 * - query:          La consulta actual del usuario
 * - loading:        true mientras el agente está procesando
 * - error:          Mensaje de error (o null si no hay error)
 * - results:        Lista de propiedades devueltas por el agente
 * - agentReasoning: Metadatos del razonamiento (herramienta usada, parámetros)
 * - answer:         Respuesta en texto del agente
 * - searchHistory:  Historial de búsquedas de la sesión actual
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

// defineStore recibe:
// 1. Un ID único ('search') — identifica este store en devtools
// 2. Una función de setup (Composition API style)
export const useSearchStore = defineStore('search', () => {

  // ── Estado reactivo ──────────────────────────────────────────────────────────
  // Cada ref() crea una variable reactiva: cuando cambia, Vue re-renderiza
  // automáticamente los componentes que la usan.

  /** Consulta actual del usuario (texto en el SearchBar) */
  const query = ref('')

  /** true mientras se espera respuesta del backend */
  const loading = ref(false)

  /** Mensaje de error o null si todo está bien */
  const error = ref(null)

  /** Lista de propiedades devueltas por la última búsqueda */
  const results = ref([])

  /** Respuesta en lenguaje natural del agente */
  const answer = ref('')

  /**
   * Metadatos del razonamiento del agente.
   * Estructura: { tool_used, tool_params }
   * Se muestra en el AgentReasoningPanel.vue
   */
  const agentReasoning = ref(null)

  /**
   * Historial de búsquedas de la sesión actual.
   * Cada entrada: { id, query, timestamp, resultCount, tool_used }
   * No persiste al recargar la página (solo en memoria).
   */
  const searchHistory = ref([])

  // ── Acciones ─────────────────────────────────────────────────────────────────
  // Las acciones son funciones que modifican el estado.
  // En Pinia con Composition API, son simplemente funciones normales.

  /**
   * submitSearch
   * ------------
   * Acción principal: envía la consulta al backend y actualiza el estado.
   *
   * @param {string} userQuery - Texto de la consulta del usuario
   *
   * Flujo:
   * 1. Limpia el estado anterior (error, results, agentReasoning)
   * 2. Activa el estado de carga (loading = true)
   * 3. POST /api/search con la query
   * 4. Actualiza results, answer, agentReasoning con la respuesta
   * 5. Agrega la búsqueda al historial
   * 6. Desactiva el estado de carga (loading = false)
   */
  async function submitSearch(userQuery) {
    // No hacer nada si la query está vacía
    if (!userQuery || !userQuery.trim()) return

    // 1. Preparar el estado para una nueva búsqueda
    query.value = userQuery.trim()
    loading.value = true
    error.value = null
    results.value = []
    answer.value = ''
    agentReasoning.value = null

    try {
      // 2. Llamada al backend FastAPI
      // axios maneja automáticamente JSON serialization/deserialization
      const response = await axios.post('/api/search', {
        query: query.value,
      })

      const data = response.data

      // 3. Actualizar el estado con la respuesta del agente
      answer.value = data.answer || ''
      results.value = data.results || []

      // 4. Guardar metadatos de razonamiento para el panel del agente
      if (data.tool_used) {
        agentReasoning.value = {
          tool_used:   data.tool_used,
          tool_params: data.tool_params || {},
        }
      }

      // 5. Agregar al historial de búsquedas de la sesión
      searchHistory.value.unshift({
        id:          Date.now(),                         // ID único para el v-key
        query:       query.value,
        timestamp:   new Date().toLocaleTimeString('es-GT', { hour: '2-digit', minute: '2-digit' }),
        resultCount: results.value.length,
        tool_used:   data.tool_used || null,
      })

      // Limitar el historial a las últimas 10 búsquedas
      if (searchHistory.value.length > 10) {
        searchHistory.value = searchHistory.value.slice(0, 10)
      }

    } catch (err) {
      // Manejo de errores: extraemos el mensaje más descriptivo posible
      if (err.response) {
        // Error HTTP del servidor (4xx, 5xx)
        error.value = err.response.data?.detail || `Error del servidor: ${err.response.status}`
      } else if (err.request) {
        // La petición se hizo pero no llegó respuesta (backend caído)
        error.value = 'No se pudo conectar con el servidor. Verifica que el backend esté corriendo.'
      } else {
        // Error de configuración de la petición
        error.value = err.message || 'Error inesperado'
      }
    } finally {
      // 6. Siempre desactivar el estado de carga al terminar
      loading.value = false
    }
  }

  /**
   * clearSearch
   * -----------
   * Limpia los resultados actuales (pero mantiene el historial).
   * Útil si el usuario quiere empezar una búsqueda nueva desde cero.
   */
  function clearSearch() {
    query.value = ''
    results.value = []
    answer.value = ''
    error.value = null
    agentReasoning.value = null
  }

  /**
   * repeatSearch
   * ------------
   * Re-ejecuta una búsqueda del historial.
   * @param {string} historicQuery - Query a repetir
   */
  async function repeatSearch(historicQuery) {
    await submitSearch(historicQuery)
  }

  // ── Retornar estado y acciones públicas ───────────────────────────────────────
  // Solo lo que retornamos aquí es accesible desde los componentes.
  return {
    // Estado (readonly recomendado desde componentes — modificar via acciones)
    query,
    loading,
    error,
    results,
    answer,
    agentReasoning,
    searchHistory,
    // Acciones
    submitSearch,
    clearSearch,
    repeatSearch,
  }
})
