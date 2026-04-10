<!--
  App.vue
  -------
  Componente raíz de la aplicación Palo Blanco.
  Incluye: barra de progreso animada, spinner central, typing indicator,
  skeleton staggered, y panel de razonamiento con rich markdown.
-->

<template>
  <div class="min-h-screen flex flex-col bg-gray-50">

    <!-- ── Barra de progreso en la parte superior de la página ──────── -->
    <!--
      Se muestra como una barra delgada (#3px) con gradiente azul→rojo→azul
      que corre de izquierda a derecha mientras el agente procesa.
      La clase CSS .progress-bar y .running están definidas en style.css.
    -->
    <div
      class="progress-bar"
      :class="{ running: store.loading, done: progressDone }"
    />

    <!-- ════════════════════════════════════════════════════════════════
         HEADER
         ════════════════════════════════════════════════════════════════ -->
    <header class="bg-pb-blue shadow-lg relative z-10">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div class="flex items-center gap-4">
          <div class="flex-shrink-0">
            <svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg"
              class="drop-shadow-md" aria-hidden="true">
              <path d="M26 4L48 20V48H4V20L26 4Z" fill="#FEFEFE" stroke="#FEFEFE" stroke-width="1"/>
              <rect x="13" y="22" width="10" height="10" fill="#C72038"/>
              <rect x="25" y="22" width="10" height="10" fill="#C72038"/>
              <rect x="13" y="34" width="10" height="10" fill="#C72038"/>
              <rect x="25" y="34" width="10" height="10" fill="#C72038"/>
            </svg>
          </div>
          <div>
            <h1 class="text-pb-white text-xl font-bold leading-tight tracking-tight">
              Desarrollos Palo Blanco
            </h1>
            <p class="text-pb-white/70 text-sm">
              Buscador inteligente de propiedades — Ciudad de Guatemala
            </p>
          </div>
        </div>
      </div>
    </header>

    <!-- ════════════════════════════════════════════════════════════════
         HERO / BUSCADOR
         ════════════════════════════════════════════════════════════════ -->
    <section class="bg-gradient-to-b from-pb-blue to-pb-blue/90 py-10 px-4">
      <div class="max-w-7xl mx-auto">
        <p class="text-center text-pb-white/80 text-sm mb-6 max-w-xl mx-auto">
          Describe la propiedad que buscas en tus propias palabras.
          Nuestro agente IA encontrará las mejores opciones para ti.
        </p>
        <SearchBar />
      </div>
    </section>

    <!-- ════════════════════════════════════════════════════════════════
         CONTENIDO PRINCIPAL
         ════════════════════════════════════════════════════════════════ -->
    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-6">

      <!-- Panel de razonamiento del agente -->
      <transition name="reasoning-panel">
        <div v-if="store.agentReasoning" class="mb-6">
          <AgentReasoningPanel
            :reasoning="store.agentReasoning"
            :result-count="store.results.length"
            :answer="store.answer"
          />
        </div>
      </transition>

      <!-- Layout: resultados + historial -->
      <div class="flex gap-6">

        <!-- ── Columna principal ─────────────────────────────────────── -->
        <div class="flex-1 min-w-0">

          <!-- Estado CARGANDO: spinner central + typing indicator + skeletons -->
          <div v-if="store.loading">

            <!-- Typing indicator: el agente "está pensando" -->
            <div class="flex items-center gap-3 mb-6 animate-fade-in">
              <div class="pb-spinner"></div>
              <div class="flex flex-col">
                <span class="text-sm font-medium text-pb-dark">El agente está procesando tu consulta</span>
                <!-- Puntos animados de escritura -->
                <div class="flex items-center gap-1 mt-1">
                  <span class="text-xs text-pb-slate">Analizando intención</span>
                  <span
                    v-for="i in 3" :key="i"
                    class="inline-block w-1 h-1 rounded-full bg-pb-blue"
                    :style="{ animationDelay: `${(i - 1) * 0.2}s` }"
                    style="animation: typingDot 1.2s ease-in-out infinite"
                  />
                </div>
              </div>
            </div>

            <!-- Skeleton cards con entrada escalonada (stagger) -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <div
                v-for="n in 6"
                :key="`skeleton-${n}`"
                class="bg-pb-white rounded-xl shadow-md overflow-hidden"
                :style="{ animationDelay: `${n * 0.08}s`, opacity: 0, animation: `fadeIn 0.4s ease-out ${n * 0.08}s forwards` }"
              >
                <div class="aspect-video skeleton"></div>
                <div class="p-4 space-y-3">
                  <div class="skeleton h-5 w-3/4"></div>
                  <div class="skeleton h-4 w-1/2"></div>
                  <div class="skeleton h-3 w-full"></div>
                  <div class="skeleton h-3 w-5/6"></div>
                  <div class="flex gap-3 pt-2">
                    <div class="skeleton h-4 w-12"></div>
                    <div class="skeleton h-4 w-12"></div>
                    <div class="skeleton h-4 w-16"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Estado ERROR -->
          <div
            v-else-if="store.error"
            class="bg-red-50 border border-red-200 rounded-xl p-6 text-center animate-fade-in"
          >
            <div class="text-pb-red text-4xl mb-3" aria-hidden="true">⚠️</div>
            <h3 class="font-semibold text-pb-dark mb-1">Ocurrió un error</h3>
            <p class="text-sm text-gray-500 mb-4">{{ store.error }}</p>
            <button @click="store.clearSearch()" class="btn-primary text-sm py-2 px-4">
              Intentar de nuevo
            </button>
          </div>

          <!-- Estado SIN RESULTADOS: el agente usó herramienta pero no encontró nada -->
          <div
            v-else-if="!store.loading && store.answer && store.results.length === 0 && store.agentReasoning"
            class="bg-pb-white border border-gray-100 rounded-xl p-8 text-center animate-fade-in shadow-sm"
          >
            <div class="text-5xl mb-4" aria-hidden="true">🔍</div>
            <h3 class="font-semibold text-pb-dark mb-2">Sin resultados</h3>
            <p class="text-sm text-gray-500 max-w-sm mx-auto">
              No encontramos propiedades con esos criterios.
              Intenta ampliar los filtros o usar términos diferentes.
            </p>
          </div>

          <!-- Estado RESPUESTA SIN HERRAMIENTA: el agente respondió en texto sin llamar tool -->
          <div
            v-else-if="!store.loading && store.answer && store.results.length === 0 && !store.agentReasoning"
            class="bg-pb-white border border-pb-blue/20 rounded-xl p-6 animate-fade-in shadow-sm"
          >
            <div class="flex items-start gap-3">
              <span class="text-2xl flex-shrink-0">🤖</span>
              <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-pb-slate mb-2">
                  Respuesta del Agente
                </p>
                <p class="text-sm text-pb-dark leading-relaxed">{{ store.answer }}</p>
              </div>
            </div>
          </div>

          <!-- Estado RESULTADOS -->
          <div v-if="store.results.length > 0 && !store.loading">
            <div class="flex items-center justify-between mb-4">
              <p class="text-sm text-pb-slate">
                <span class="font-semibold text-pb-dark">{{ store.results.length }}</span>
                propiedad{{ store.results.length !== 1 ? 'es' : '' }} encontrada{{ store.results.length !== 1 ? 's' : '' }}
              </p>
              <button
                @click="store.clearSearch()"
                class="text-xs text-gray-400 hover:text-pb-red transition-colors"
              >
                Limpiar resultados
              </button>
            </div>
            <TransitionGroup
              tag="div"
              name="card-list"
              class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"
            >
              <PropertyCard
                v-for="property in store.results"
                :key="property.id"
                :property="property"
                @click="handlePropertyClick"
              />
            </TransitionGroup>
          </div>

          <!-- Estado INICIAL (bienvenida) -->
          <div
            v-if="!store.loading && !store.answer && !store.error && store.results.length === 0"
            class="text-center py-16 animate-fade-in"
          >
            <div class="text-6xl mb-4" aria-hidden="true">🏡</div>
            <h2 class="text-xl font-semibold text-pb-dark mb-2">
              Bienvenido al buscador de Palo Blanco
            </h2>
            <p class="text-gray-500 text-sm max-w-md mx-auto">
              Usa el buscador de arriba para encontrar propiedades en lenguaje natural.
              Prueba algo como <em>"Casas de 3 habitaciones en Zona 10"</em>.
            </p>
          </div>
        </div>

        <!-- ── Historial lateral ──────────────────────────────────────── -->
        <aside
          v-if="store.searchHistory.length > 0"
          class="hidden lg:block w-64 flex-shrink-0"
        >
          <div class="bg-pb-white rounded-xl shadow-sm border border-gray-100 p-4 sticky top-4">
            <h3 class="text-xs font-semibold uppercase tracking-wider text-pb-slate mb-3">
              Historial de búsquedas
            </h3>
            <ul class="space-y-2">
              <li v-for="entry in store.searchHistory" :key="entry.id">
                <button
                  @click="store.repeatSearch(entry.query)"
                  :disabled="store.loading"
                  class="w-full text-left text-xs p-2 rounded-lg hover:bg-pb-blue/5 hover:border-pb-blue/20 border border-transparent transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed group"
                >
                  <p class="text-pb-dark font-medium truncate group-hover:text-pb-blue">
                    {{ entry.query }}
                  </p>
                  <div class="flex items-center gap-1 mt-0.5 text-gray-400">
                    <span>{{ entry.timestamp }}</span>
                    <span>·</span>
                    <span v-if="entry.tool_used" class="text-pb-slate/70">{{ entry.tool_used }}</span>
                    <span>·</span>
                    <span>{{ entry.resultCount }} res.</span>
                  </div>
                </button>
              </li>
            </ul>
            <button
              @click="store.searchHistory = []"
              class="mt-3 text-xs text-gray-300 hover:text-pb-red w-full text-center transition-colors"
            >
              Limpiar historial
            </button>
          </div>
        </aside>

      </div>
    </main>

    <!-- ════════════════════════════════════════════════════════════════
         FOOTER
         ════════════════════════════════════════════════════════════════ -->
    <footer class="bg-pb-dark text-pb-white/60 text-center text-xs py-4 mt-auto">
      © 2024 Desarrollos Palo Blanco · Ciudad de Guatemala ·
      <span class="text-pb-white/40">Agente IA powered by OpenAI</span>
    </footer>

    <!-- ════════════════════════════════════════════════════════════════
         MODAL DE DETALLE DE PROPIEDAD
         Se renderiza via Teleport directamente en <body>
         ════════════════════════════════════════════════════════════════ -->
    <PropertyModal
      :property="selectedProperty"
      @close="closeModal"
    />

  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useSearchStore } from './stores/search.js'
import SearchBar from './components/SearchBar.vue'
import PropertyCard from './components/PropertyCard.vue'
import AgentReasoningPanel from './components/AgentReasoningPanel.vue'
import PropertyModal from './components/PropertyModal.vue'

const store = useSearchStore()

// ── Barra de progreso ──────────────────────────────────────────────────────────
const progressDone = ref(false)
watch(() => store.loading, (newVal, oldVal) => {
  if (oldVal === true && newVal === false) {
    progressDone.value = true
    setTimeout(() => { progressDone.value = false }, 600)
  }
})

// ── Modal de detalle ───────────────────────────────────────────────────────────
// selectedProperty: la propiedad activa en el modal. null = modal cerrado.
const selectedProperty = ref(null)

function handlePropertyClick(propertyId) {
  // Buscar la propiedad en los resultados actuales del store
  const found = store.results.find(p => p.id === propertyId)
  if (found) {
    selectedProperty.value = found
  }
}

function closeModal() {
  selectedProperty.value = null
}

// Cerrar modal con Escape
function onKeydown(e) {
  if (e.key === 'Escape') closeModal()
}
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
/* TransitionGroup de PropertyCards */
.card-list-enter-active { transition: all 0.35s ease-out; }
.card-list-leave-active  { transition: all 0.2s ease-in; }
.card-list-enter-from    { opacity: 0; transform: translateY(20px); }
.card-list-leave-to      { opacity: 0; transform: scale(0.95); }

/* Transición del panel de razonamiento */
.reasoning-panel-enter-active { transition: all 0.4s ease-out; }
.reasoning-panel-leave-active { transition: all 0.25s ease-in; }
.reasoning-panel-enter-from   { opacity: 0; transform: translateY(-10px); }
.reasoning-panel-leave-to     { opacity: 0; transform: translateY(-10px); }

/* Keyframes para los skeleton staggered (usados con :style inline) */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Keyframes para los puntos de typing */
@keyframes typingDot {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40%           { transform: scale(1);   opacity: 1; }
}
</style>
