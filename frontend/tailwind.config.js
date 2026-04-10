/**
 * tailwind.config.js
 * ------------------
 * Configuración de Tailwind CSS con los colores corporativos de Palo Blanco.
 *
 * Paleta de colores extraída del logo:
 * - pb-blue  (#2E5797) → Azul principal — headers, botones primarios, badges
 * - pb-red   (#C72038) → Rojo corporativo — acentos, precios, alertas
 * - pb-white (#FEFEFE) → Blanco suave — fondos de cards y texto sobre oscuro
 * - pb-dark  (#555252) → Gris oscuro — texto principal, descripciones
 * - pb-slate (#475468) → Gris azulado — paneles secundarios, fondos de razonamiento
 *
 * Los colores se usan como: bg-pb-blue, text-pb-red, border-pb-slate, etc.
 */

/** @type {import('tailwindcss').Config} */
export default {
  // content: archivos donde Tailwind buscará clases para incluir en el bundle
  // (solo incluye clases que realmente se usan — tree-shaking de CSS)
  content: [
    './index.html',
    './src/**/*.{vue,js,ts,jsx,tsx}',
  ],

  theme: {
    extend: {
      // ── Colores corporativos Palo Blanco ──────────────────────────────────
      colors: {
        'pb-blue':  '#2E5797',   // Azul principal
        'pb-red':   '#C72038',   // Rojo corporativo
        'pb-white': '#FEFEFE',   // Blanco suave
        'pb-dark':  '#555252',   // Gris oscuro
        'pb-slate': '#475468',   // Gris azulado
      },

      // ── Animaciones personalizadas ─────────────────────────────────────────
      keyframes: {
        shimmer: {
          '0%':   { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        slideDown: {
          '0%':   { opacity: '0', transform: 'translateY(-12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%':   { opacity: '0', transform: 'translateY(16px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        softPulse: {
          '0%, 100%': { opacity: '1' },
          '50%':      { opacity: '0.6' },
        },
        // Puntos de escritura del agente (typing indicator)
        typingDot: {
          '0%, 80%, 100%': { transform: 'scale(0.6)', opacity: '0.4' },
          '40%':           { transform: 'scale(1)',   opacity: '1'   },
        },
        // Entrada de izquierda a derecha (tool badge)
        slideRight: {
          '0%':   { opacity: '0', transform: 'translateX(-8px)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        // Efecto de brillo en el borde del input buscando
        borderPulse: {
          '0%, 100%': { boxShadow: '0 0 0 0 rgba(46,87,151,0)' },
          '50%':      { boxShadow: '0 0 0 4px rgba(46,87,151,0.25)' },
        },
      },
      animation: {
        shimmer:       'shimmer 1.8s infinite linear',
        'slide-down':  'slideDown 0.35s ease-out',
        'fade-in':     'fadeIn 0.4s ease-out',
        'soft-pulse':  'softPulse 1.5s ease-in-out infinite',
        'typing-dot':  'typingDot 1.2s ease-in-out infinite',
        'slide-right': 'slideRight 0.3s ease-out',
        'border-pulse':'borderPulse 1.5s ease-in-out infinite',
      },
    },
  },

  plugins: [],
}
