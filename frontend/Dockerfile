# ── Palo Blanco — Frontend Dockerfile ─────────────────────────────────────────
# No usamos nginx. Vite preview sirve el build y aplica el proxy definido
# en vite.config.js (preview.proxy) para redirigir /api y /images al backend.

FROM node:20-alpine

WORKDIR /app

# Copiamos package.json y package-lock.json primero para aprovechar caché de Docker.
# Si los archivos de dependencias no cambian, esta capa se reutiliza.
COPY package*.json .

# npm ci: instalación limpia y reproducible (usa package-lock.json exacto)
RUN npm install

# Copiamos el resto del código fuente
COPY . .

# Construimos la aplicación para producción
# El output va a /app/dist
RUN npm run build

# Puerto que expone el servidor de preview de Vite
EXPOSE 8080

# Vite preview sirve /app/dist y aplica proxy según vite.config.js
CMD ["npm", "run", "preview"]
