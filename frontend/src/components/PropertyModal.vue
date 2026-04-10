<!--
  PropertyModal.vue
  -----------------
  Modal de detalle de propiedad.

  Se abre al hacer clic en cualquier PropertyCard.
  Muestra imagen grande, todos los campos de la propiedad,
  y un botón de WhatsApp para contactar al agente.

  PROPS:
  - property (Object | null): propiedad a mostrar. null = modal cerrado.

  EVENTOS:
  - close: emitido cuando el usuario cierra el modal

  CIERRE:
  - Clic en la X
  - Clic en el backdrop (fuera del modal)
  - Tecla Escape
-->

<template>
  <!-- Teleport renderiza el modal directamente en <body>
       para evitar problemas de z-index con elementos padre -->
  <Teleport to="body">
    <Transition name="modal-fade">
      <div
        v-if="property"
        class="fixed inset-0 z-50 flex items-center justify-center p-4"
        @click.self="$emit('close')"
        role="dialog"
        aria-modal="true"
        :aria-label="`Detalle de ${property?.titulo}`"
      >
        <!-- Backdrop oscuro con blur -->
        <div class="absolute inset-0 bg-pb-dark/70 backdrop-blur-sm" @click="$emit('close')" />

        <!-- Contenedor del modal -->
        <div
          class="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto bg-pb-white rounded-2xl shadow-2xl z-10"
          @click.stop
        >

          <!-- ── Imagen hero ──────────────────────────────────────────── -->
          <div class="relative aspect-video bg-gray-100 overflow-hidden rounded-t-2xl">
            <img
              :src="property.imagen || ''"
              :alt="`Foto de ${property.titulo}`"
              class="w-full h-full object-cover"
              @error="handleImageError"
            />

            <!-- Botón cerrar (X) -->
            <button
              @click="$emit('close')"
              class="absolute top-3 right-3 bg-pb-dark/60 hover:bg-pb-dark text-white rounded-full w-9 h-9 flex items-center justify-center transition-colors backdrop-blur-sm"
              aria-label="Cerrar modal"
            >
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
              </svg>
            </button>

            <!-- Badge de tipo sobre la imagen -->
            <span
              class="absolute top-3 left-3 tipo-badge shadow-md text-sm"
              :class="tipoBadgeClass"
            >
              {{ tipoLabel }}
            </span>
          </div>

          <!-- ── Contenido ────────────────────────────────────────────── -->
          <div class="p-6">

            <!-- Título y precio -->
            <div class="flex items-start justify-between gap-4 mb-1">
              <h2 class="text-xl font-bold text-pb-dark leading-snug">
                {{ property.titulo }}
              </h2>
            </div>

            <!-- Precio destacado -->
            <p class="text-2xl font-extrabold text-pb-blue mb-3">
              {{ precioFormateado }}
            </p>

            <!-- Ubicación -->
            <div class="flex items-center gap-1.5 text-pb-slate text-sm mb-4">
              <svg class="w-4 h-4 text-pb-red flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd"
                  d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z"
                  clip-rule="evenodd"/>
              </svg>
              <span>{{ property.ubicacion }}</span>
            </div>

            <!-- Características: habitaciones, baños, área -->
            <div class="grid grid-cols-3 gap-3 mb-5">

              <div
                v-if="property.habitaciones != null"
                class="flex flex-col items-center bg-gray-50 rounded-xl p-3 border border-gray-100"
              >
                <span class="text-2xl mb-1">🛏</span>
                <span class="text-lg font-bold text-pb-dark">{{ property.habitaciones }}</span>
                <span class="text-xs text-gray-400">Habitaciones</span>
              </div>

              <div
                v-if="property.banos != null"
                class="flex flex-col items-center bg-gray-50 rounded-xl p-3 border border-gray-100"
              >
                <span class="text-2xl mb-1">🚿</span>
                <span class="text-lg font-bold text-pb-dark">{{ property.banos }}</span>
                <span class="text-xs text-gray-400">Baños</span>
              </div>

              <div
                v-if="property.area_m2 != null"
                class="flex flex-col items-center bg-gray-50 rounded-xl p-3 border border-gray-100"
              >
                <span class="text-2xl mb-1">📐</span>
                <span class="text-lg font-bold text-pb-dark">{{ property.area_m2 }}</span>
                <span class="text-xs text-gray-400">m²</span>
              </div>
            </div>

            <!-- Descripción -->
            <div v-if="property.descripcion" class="mb-5">
              <h3 class="text-xs font-semibold uppercase tracking-wider text-pb-slate mb-2">
                Descripción
              </h3>
              <p class="text-sm text-pb-dark leading-relaxed">
                {{ property.descripcion }}
              </p>
            </div>

            <!-- Fecha de publicación -->
            <p
              v-if="property.fecha_publicacion"
              class="text-xs text-gray-400 mb-5"
            >
              Publicado el {{ formatFecha(property.fecha_publicacion) }}
            </p>

            <!-- ── Botón de WhatsApp ────────────────────────────────── -->
            <!--
              Abre WhatsApp Web/App con número y mensaje pre-cargado.
              El mensaje incluye el título de la propiedad para que el
              agente sepa de cuál se trata.
              target="_blank" + rel="noopener noreferrer" por seguridad.
            -->
            <a
              :href="whatsappLink"
              target="_blank"
              rel="noopener noreferrer"
              class="
                flex items-center justify-center gap-3
                w-full py-4 px-6 rounded-xl
                bg-green-500 hover:bg-green-600 active:scale-[0.98]
                text-white font-bold text-base
                transition-all duration-200 shadow-md hover:shadow-lg
                select-none
              "
            >
              <!-- SVG oficial de WhatsApp -->
              <svg class="w-6 h-6 flex-shrink-0" fill="currentColor" viewBox="0 0 24 24">
                <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
              </svg>
              Contactar Agente por WhatsApp
            </a>

            <!-- Número de referencia -->
            <p class="text-center text-xs text-gray-400 mt-2">
              Ref. #{{ property.id }} · Desarrollos Palo Blanco
            </p>

          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue'

// ── Props ──────────────────────────────────────────────────────────────────────
const props = defineProps({
  property: { type: Object, default: null },
})

// ── Emits ──────────────────────────────────────────────────────────────────────
defineEmits(['close'])

// ── Computed ──────────────────────────────────────────────────────────────────

/** Precio formateado en GTQ */
const precioFormateado = computed(() => {
  if (!props.property?.precio) return ''
  return new Intl.NumberFormat('es-GT', {
    style: 'currency',
    currency: 'GTQ',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(props.property.precio)
})

/** Badge del tipo de propiedad */
const tipoLabel = computed(() => ({
  casa:         '🏠 Casa',
  departamento: '🏢 Departamento',
  terreno:      '🌿 Terreno',
  oficina:      '💼 Oficina',
}[props.property?.tipo] ?? props.property?.tipo))

const tipoBadgeClass = computed(() => ({
  casa:         'bg-green-100 text-green-800',
  departamento: 'bg-blue-100 text-blue-800',
  terreno:      'bg-amber-100 text-amber-800',
  oficina:      'bg-purple-100 text-purple-800',
}[props.property?.tipo] ?? 'bg-gray-100 text-gray-800'))

/**
 * whatsappLink
 * Construye el enlace de WhatsApp con:
 * - Número: +50235672046
 * - Mensaje pre-cargado incluyendo el título de la propiedad
 */
const whatsappLink = computed(() => {
  const phone = '50235672046'
  const message = `Hola, estoy interesado en la propiedad que encontré en la página de Desarrollos Palo Blanco: *${props.property?.titulo}* (Ref. #${props.property?.id}). ¿Me pueden dar más información?`
  return `https://wa.me/${phone}?text=${encodeURIComponent(message)}`
})

/** Formatea fecha ISO a formato legible en español */
function formatFecha(fecha) {
  if (!fecha) return ''
  return new Date(fecha + 'T00:00:00').toLocaleDateString('es-GT', {
    year: 'numeric', month: 'long', day: 'numeric',
  })
}

/** Fallback si la imagen falla */
function handleImageError(event) {
  event.target.src = `data:image/svg+xml,${encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450">
      <rect width="800" height="450" fill="#e2e8f0"/>
      <text x="400" y="200" text-anchor="middle" font-size="72">🏠</text>
      <text x="400" y="260" text-anchor="middle" font-family="sans-serif" font-size="20" fill="#94a3b8">Imagen no disponible</text>
    </svg>
  `)}`
}
</script>

<style scoped>
/* Animación de entrada/salida del modal */
.modal-fade-enter-active { transition: all 0.25s ease-out; }
.modal-fade-leave-active { transition: all 0.2s ease-in; }

.modal-fade-enter-from .relative,
.modal-fade-leave-to .relative {
  transform: scale(0.95) translateY(10px);
  opacity: 0;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
</style>
