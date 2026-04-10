<!--
  AgentReasoningPanel.vue
  -----------------------
  Panel de razonamiento del agente con soporte de Rich Markdown.

  La respuesta del agente (campo `answer`) se parsea con marked.js y
  se sanitiza con DOMPurify antes de inyectarse como HTML seguro.
  Esto permite que el LLM use **negritas**, listas, tablas, etc.

  PROPS:
  - reasoning    (Object):  { tool_used, tool_params }
  - resultCount  (Number):  Cantidad de resultados
  - answer       (String):  Texto markdown del agente
-->

<template>
  <div
    class="w-full rounded-xl overflow-hidden border border-pb-slate/20 shadow-md animate-slide-down"
    role="region"
    aria-label="Panel de razonamiento del agente"
  >

    <!-- ── Header (siempre visible) ───────────────────────────────────── -->
    <div
      class="flex items-center justify-between bg-pb-slate text-pb-white px-4 py-3 cursor-pointer hover:bg-pb-slate/90 transition-colors"
      @click="toggleExpanded"
      :aria-expanded="isExpanded"
    >
      <!-- Izquierda: ícono + nombre de herramienta -->
      <div class="flex items-center gap-3">
        <div class="text-xl" aria-hidden="true">🤖</div>
        <div>
          <p class="text-xs font-semibold uppercase tracking-wider text-pb-white/70">
            Razonamiento del Agente
          </p>
          <!-- Badge animado con el nombre de la herramienta -->
          <div class="flex items-center gap-2 mt-0.5">
            <span
              class="text-xs font-bold px-2 py-0.5 rounded-full bg-pb-blue/50 text-pb-white flex items-center gap-1 animate-slide-right"
            >
              <span>{{ toolIcon }}</span>
              <span>{{ reasoning.tool_used }}</span>
            </span>
          </div>
        </div>
      </div>

      <!-- Derecha: contador + flecha -->
      <div class="flex items-center gap-3">
        <span
          v-if="resultCount !== null"
          class="text-xs px-2 py-1 rounded-full font-semibold bg-pb-white/10 text-pb-white"
        >
          {{ resultCount }} resultado{{ resultCount !== 1 ? 's' : '' }}
        </span>
        <svg
          class="w-4 h-4 text-pb-white/70 transition-transform duration-300"
          :class="{ 'rotate-180': isExpanded }"
          fill="none" stroke="currentColor" viewBox="0 0 24 24"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
        </svg>
      </div>
    </div>

    <!-- ── Cuerpo expandible ───────────────────────────────────────────── -->
    <transition name="panel-body">
      <div v-show="isExpanded" class="bg-pb-slate/5 border-t border-pb-slate/10">

        <!-- Respuesta del agente en RICH MARKDOWN ────────────────────── -->
        <div v-if="answer" class="px-4 pt-4 pb-3">

          <!-- Label de sección -->
          <p class="text-xs font-semibold uppercase tracking-wider text-pb-slate mb-2 flex items-center gap-1.5">
            <span>💬</span> Respuesta del Agente
          </p>

          <!--
            v-html inyecta el HTML parseado por marked.js.
            DOMPurify elimina cualquier script/atributo peligroso antes de inyectar.
            La clase .agent-markdown aplica todos los estilos del style.css.
          -->
          <div
            class="agent-markdown bg-white rounded-lg px-4 py-3 shadow-sm border border-gray-100"
            v-html="safeAnswerHtml"
          />
        </div>

        <!-- Parámetros de la herramienta ─────────────────────────────── -->
        <div class="px-4 pb-4" :class="answer ? 'pt-1' : 'pt-3'">

          <p class="text-xs font-semibold uppercase tracking-wider text-pb-slate mb-2 flex items-center gap-1.5">
            <span>⚙️</span> Herramienta: <code class="text-pb-blue font-mono ml-1">{{ reasoning.tool_used }}</code>
          </p>

          <!-- Sin parámetros -->
          <div v-if="!hasParams" class="text-xs text-gray-400 italic">
            Sin parámetros de filtro (búsqueda general)
          </div>

          <!-- Parámetros como chips visuales -->
          <div v-else class="flex flex-wrap gap-2">
            <div
              v-for="(value, key) in reasoning.tool_params"
              :key="key"
              class="flex items-center gap-1.5 bg-white border border-gray-200 rounded-lg px-2.5 py-1.5 text-xs shadow-sm"
            >
              <!-- Nombre del parámetro -->
              <span class="font-semibold text-pb-blue">{{ key }}</span>
              <span class="text-gray-300">→</span>
              <!-- Valor -->
              <span class="text-pb-red font-medium font-mono">
                {{ typeof value === 'string' ? `"${value}"` : value }}
              </span>
            </div>
          </div>

          <!-- Descripción de la herramienta -->
          <p class="mt-3 text-xs text-gray-400 border-t border-gray-100 pt-2">
            {{ toolDescription }}
          </p>
        </div>

      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

// ── Configuración de marked ────────────────────────────────────────────────────
// Activamos GFM (GitHub Flavored Markdown): tablas, listas de tareas, etc.
marked.setOptions({
  gfm: true,       // GitHub Flavored Markdown (tablas, strikethrough, etc.)
  breaks: true,    // Convierte saltos de línea simples en <br> (como WhatsApp)
})

// ── Props ──────────────────────────────────────────────────────────────────────
const props = defineProps({
  reasoning:   { type: Object, required: true },
  resultCount: { type: Number, default: null },
  answer:      { type: String, default: '' },
})

// ── Estado local ───────────────────────────────────────────────────────────────
const isExpanded = ref(true)

// ── Computed ──────────────────────────────────────────────────────────────────

/**
 * safeAnswerHtml
 * Convierte el markdown del agente a HTML seguro:
 * 1. marked.parse() → convierte markdown a HTML crudo
 * 2. DOMPurify.sanitize() → elimina XSS (scripts, event handlers, etc.)
 */
const safeAnswerHtml = computed(() => {
  if (!props.answer) return ''
  const rawHtml = marked.parse(props.answer)
  return DOMPurify.sanitize(rawHtml, {
    ALLOWED_TAGS: ['p','strong','em','ul','ol','li','h1','h2','h3','h4',
                   'code','pre','blockquote','hr','br','table','thead',
                   'tbody','tr','th','td','a','span'],
    ALLOWED_ATTR: ['href', 'target', 'class'],
  })
})

const hasParams = computed(() =>
  props.reasoning.tool_params &&
  Object.keys(props.reasoning.tool_params).length > 0
)

const toolIcon = computed(() => ({
  search_properties:   '🔍',
  get_property_detail: '📋',
  get_stats:           '📊',
}[props.reasoning.tool_used] ?? '⚙️'))

const toolDescription = computed(() => ({
  search_properties:   'Busca propiedades aplicando filtros en la base de datos. Todos los parámetros son opcionales.',
  get_property_detail: 'Retorna todos los campos de una propiedad específica dado su ID numérico.',
  get_stats:           'Calcula estadísticas agregadas: precio promedio, conteo por tipo y rangos de precio.',
}[props.reasoning.tool_used] ?? 'Herramienta del agente.'))

function toggleExpanded() {
  isExpanded.value = !isExpanded.value
}
</script>

<style scoped>
/* Transición suave del cuerpo del panel al expandir/colapsar */
.panel-body-enter-active,
.panel-body-leave-active {
  transition: max-height 0.35s ease, opacity 0.3s ease;
  max-height: 600px;
  overflow: hidden;
}
.panel-body-enter-from,
.panel-body-leave-to {
  max-height: 0;
  opacity: 0;
}
</style>
