<!--
  PropertyCard.vue
  ----------------
  Tarjeta visual para mostrar una propiedad inmobiliaria.

  RESPONSABILIDAD:
  Recibir un objeto `property` como prop y renderizarlo visualmente.
  No tiene lógica de negocio — es un componente puramente de presentación.

  PROPS:
  - property (Object, requerido): Objeto con los campos de la propiedad:
    { id, titulo, descripcion, tipo, precio, habitaciones, banos,
      area_m2, ubicacion, fecha_publicacion, imagen }

  EVENTOS EMITIDOS:
  - click: Emitido cuando el usuario hace clic en la card, pasando el id.
    Útil si el padre quiere mostrar un modal de detalle.

  CARACTERÍSTICAS:
  - Imagen con lazy loading nativo (loading="lazy")
  - Precio formateado en Quetzales guatemaltecos (GTQ)
  - Badge de tipo con colores distintivos por tipo de propiedad
  - Animación de entrada (animate-fade-in de tailwind.config.js)
  - Hover: escala + sombra elevada

  USO EN EL PADRE:
  <PropertyCard
    v-for="prop in store.results"
    :key="prop.id"
    :property="prop"
  />
-->

<template>
  <!--
    Contenedor de la card.
    - property-card: clase utilitaria definida en style.css (hover, shadow, etc.)
    - animate-fade-in: animación de entrada definida en tailwind.config.js
    - @click: emite el evento con el id de la propiedad
  -->
  <article
    class="property-card animate-fade-in group"
    @click="$emit('click', property.id)"
    role="button"
    :aria-label="`Ver detalles de ${property.titulo}`"
    tabindex="0"
    @keydown.enter="$emit('click', property.id)"
  >
    <!-- ── Imagen de la propiedad ──────────────────────────────────────── -->
    <div class="relative overflow-hidden aspect-video bg-gray-100">
      <!--
        loading="lazy": el navegador solo descarga la imagen cuando está
        próxima al viewport. Esencial para performance con 15+ propiedades.

        @error: si la imagen no carga (ruta incorrecta, servidor caído),
        mostramos un placeholder gris con ícono de casa.
      -->
      <img
        :src="property.imagen || '/images/placeholder.jpg'"
        :alt="`Foto de ${property.titulo}`"
        loading="lazy"
        class="
          w-full h-full object-cover
          group-hover:scale-105
          transition-transform duration-500
        "
        @error="handleImageError"
      />

      <!-- Badge del tipo de propiedad (superpuesto sobre la imagen) -->
      <span
        class="absolute top-3 left-3 tipo-badge shadow-md"
        :class="tipoBadgeClass"
      >
        {{ tipoLabel }}
      </span>

      <!-- Precio sobre la imagen (esquina superior derecha) -->
      <div class="
        absolute top-3 right-3
        bg-pb-blue/90 text-pb-white
        text-sm font-bold px-3 py-1 rounded-lg
        backdrop-blur-sm shadow-md
      ">
        {{ precioFormateado }}
      </div>
    </div>

    <!-- ── Contenido de texto ─────────────────────────────────────────── -->
    <div class="p-4">

      <!-- Título de la propiedad -->
      <h3 class="font-bold text-pb-dark text-lg leading-tight mb-1 line-clamp-2">
        {{ property.titulo }}
      </h3>

      <!-- Ubicación con ícono de pin -->
      <div class="flex items-center gap-1 text-pb-slate text-sm mb-3">
        <svg class="w-4 h-4 flex-shrink-0 text-pb-red" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd"
            d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z"
            clip-rule="evenodd" />
        </svg>
        <span class="truncate">{{ property.ubicacion || 'Ubicación no especificada' }}</span>
      </div>

      <!-- Descripción (truncada a 2 líneas) -->
      <p
        v-if="property.descripcion"
        class="text-gray-500 text-sm line-clamp-2 mb-3"
      >
        {{ property.descripcion }}
      </p>

      <!-- ── Características (habitaciones, baños, área) ───────────────── -->
      <!--
        Solo mostramos las características que aplican al tipo de propiedad.
        Los terrenos no tienen habitaciones ni baños; las oficinas tampoco.
      -->
      <div class="flex items-center gap-4 text-pb-dark text-sm border-t border-gray-100 pt-3">

        <!-- Habitaciones (solo si existe el dato) -->
        <div
          v-if="property.habitaciones != null"
          class="flex items-center gap-1.5"
          :title="`${property.habitaciones} habitaciones`"
        >
          <!-- SVG: ícono de cama -->
          <svg class="w-4 h-4 text-pb-slate" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
          <span class="font-medium">{{ property.habitaciones }}</span>
          <span class="text-gray-400 text-xs">hab.</span>
        </div>

        <!-- Baños (solo si existe el dato) -->
        <div
          v-if="property.banos != null"
          class="flex items-center gap-1.5"
          :title="`${property.banos} baños`"
        >
          <!-- SVG: ícono de ducha/baño -->
          <svg class="w-4 h-4 text-pb-slate" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <span class="font-medium">{{ property.banos }}</span>
          <span class="text-gray-400 text-xs">baños</span>
        </div>

        <!-- Área en m² (solo si existe el dato) -->
        <div
          v-if="property.area_m2 != null"
          class="flex items-center gap-1.5"
          :title="`${property.area_m2} m²`"
        >
          <!-- SVG: ícono de cuadrado/área -->
          <svg class="w-4 h-4 text-pb-slate" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
          </svg>
          <span class="font-medium">{{ property.area_m2 }}</span>
          <span class="text-gray-400 text-xs">m²</span>
        </div>

        <!-- ID de propiedad (pequeño, a la derecha) -->
        <div class="ml-auto text-gray-300 text-xs">#{{ property.id }}</div>
      </div>
    </div>
  </article>
</template>

<script setup>
/**
 * Script del componente PropertyCard.
 *
 * Props + computed properties para formatear y colorear los datos
 * antes de mostrarlos en el template.
 */

import { computed } from 'vue'

// ── Props ──────────────────────────────────────────────────────────────────────
// defineProps() declara las props que este componente acepta.
// El objeto con tipo + required es la forma "larga" con validación automática.
const props = defineProps({
  /**
   * Objeto completo de la propiedad tal como viene del backend.
   * Required = true: Vue mostrará un warning en consola si no se pasa.
   */
  property: {
    type: Object,
    required: true,
  },
})

// ── Emits ──────────────────────────────────────────────────────────────────────
// defineEmits() declara los eventos que este componente puede emitir.
const emit = defineEmits(['click'])

// ── Computed properties ───────────────────────────────────────────────────────
// Las computed son propiedades derivadas del estado/props.
// Se recalculan automáticamente cuando cambia alguna dependencia.

/**
 * precioFormateado
 * Convierte el número de precio a formato de moneda GTQ.
 * Ejemplo: 1950000 → "Q 1,950,000"
 */
const precioFormateado = computed(() => {
  if (!props.property.precio) return 'Precio no disponible'
  return new Intl.NumberFormat('es-GT', {
    style: 'currency',
    currency: 'GTQ',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(props.property.precio)
})

/**
 * tipoLabel
 * Convierte el tipo interno a etiqueta legible con emoji.
 */
const tipoLabel = computed(() => {
  const labels = {
    casa:         '🏠 Casa',
    departamento: '🏢 Depto.',
    terreno:      '🌿 Terreno',
    oficina:      '💼 Oficina',
  }
  return labels[props.property.tipo] || props.property.tipo
})

/**
 * tipoBadgeClass
 * Retorna las clases Tailwind de color para el badge según el tipo.
 * Cada tipo tiene un color diferente para identificación visual rápida.
 */
const tipoBadgeClass = computed(() => {
  const classes = {
    casa:         'bg-green-100 text-green-800',
    departamento: 'bg-blue-100 text-blue-800',
    terreno:      'bg-amber-100 text-amber-800',
    oficina:      'bg-purple-100 text-purple-800',
  }
  return classes[props.property.tipo] || 'bg-gray-100 text-gray-800'
})

// ── Métodos ───────────────────────────────────────────────────────────────────

/**
 * handleImageError
 * Si la imagen no puede cargar (404, error de red, etc.),
 * reemplazamos el src con un SVG inline como placeholder.
 * Esto evita el ícono de imagen rota del navegador.
 *
 * @param {Event} event - Evento de error del elemento <img>
 */
function handleImageError(event) {
  // SVG inline como data URL: casa estilizada en colores Palo Blanco
  event.target.src = `data:image/svg+xml,${encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" width="400" height="225" viewBox="0 0 400 225">
      <rect width="400" height="225" fill="#e2e8f0"/>
      <text x="200" y="100" text-anchor="middle" font-size="48">🏠</text>
      <text x="200" y="145" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#94a3b8">
        Imagen no disponible
      </text>
    </svg>
  `)}`
}
</script>
