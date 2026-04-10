"""
main.py
-------
Punto de entrada de la aplicación FastAPI — Palo Blanco API

Responsabilidades:
- Crear la instancia FastAPI con metadata para Swagger
- Registrar el router de rutas (/api/*)
- Configurar CORS para permitir peticiones desde el frontend Vue.js
- Verificar la conexión a la base de datos al iniciar
- Servir imágenes directamente bajo /images/* (atajo sin prefijo /api)

Para iniciar localmente (sin Docker):
    uvicorn app.main:app --reload --port 8000

Swagger UI disponible en: http://localhost:8000/docs
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routes import router
from app.database import test_connection

IMAGES_DIR = os.getenv("IMAGES_DIR", "/app/images")

# ── Instancia FastAPI ──────────────────────────────────────────────────────────
app = FastAPI(
    title="Palo Blanco — API de Propiedades",
    description=(
        "API REST para búsqueda de propiedades inmobiliarias en Ciudad de Guatemala. "
        "Implementa un agente IA con tool calling que interpreta consultas en lenguaje natural."
    ),
    version="1.0.0",
    contact={
        "name": "Desarrollos Palo Blanco",
    },
    docs_url="/docs",       # Swagger UI
    redoc_url="/redoc",     # ReDoc alternativo
)

# ── CORS ───────────────────────────────────────────────────────────────────────
# Permite peticiones desde el frontend Vue.js (localhost:8080 en desarrollo,
# el contenedor frontend en producción Docker)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # En producción, restringir a dominios específicos
    allow_credentials=False,    # False porque usamos allow_origins=["*"]
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
# Prefijo /api para todos los endpoints de negocio
app.include_router(router, prefix="/api", tags=["Propiedades"])

# ── Imágenes estáticas bajo /images/* ─────────────────────────────────────────
# Montamos el directorio de imágenes directamente en /images (sin prefijo /api).
# Así el seed_data.sql puede usar '/images/1.jpg' y el frontend las carga sin
# necesidad de cambiar rutas.
# StaticFiles sirve archivos directamente sin pasar por el router de FastAPI.
if os.path.isdir(IMAGES_DIR):
    app.mount("/images", StaticFiles(directory=IMAGES_DIR), name="images")


# ── Eventos del ciclo de vida ──────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    """
    Al arrancar la aplicación, verifica que la base de datos sea accesible.
    Imprime un mensaje claro en los logs del contenedor.
    """
    print("=" * 60)
    print("  Palo Blanco API — Iniciando...")
    print("=" * 60)
    if test_connection():
        print("  ✓ Conexión a MySQL exitosa")
    else:
        print("  ✗ ERROR: No se pudo conectar a MySQL")
        print("    Verifica DB_HOST, DB_USER, DB_PASSWORD, DB_NAME en .env")
    print("=" * 60)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Sistema"], summary="Health check")
def health():
    """Endpoint simple para verificar que la API está en línea."""
    db_ok = test_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "unreachable",
    }


# ── Root ───────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Sistema"], summary="Info de la API")
def root():
    """Información básica de la API."""
    return {
        "app": "Palo Blanco — Buscador de Propiedades",
        "version": "1.0.0",
        "docs": "/docs",
    }
