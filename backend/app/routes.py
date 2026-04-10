"""
routes.py
---------
Endpoints REST de la API de Propiedades Palo Blanco.

Endpoints expuestos:
- POST /api/search              → Consulta al agente IA en lenguaje natural
- GET  /api/properties/{id}     → Detalle de una propiedad específica
- GET  /api/stats               → Estadísticas del catálogo
- GET  /images/{filename}       → Servir imágenes de propiedades

Todos los endpoints están documentados en Swagger: http://localhost:8000/docs
"""

import os
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.models import SearchRequest, AgentResponse, PropertyResponse, StatsResponse
from app.llm_service import run_agent
from app.database import get_db
from app.tools.get_property_detail import get_property_detail
from app.tools.get_stats import get_stats

router = APIRouter()

# Directorio donde están montadas las imágenes de propiedades (ver docker-compose)
IMAGES_DIR = os.getenv("IMAGES_DIR", "/app/images")


# ── POST /api/search ───────────────────────────────────────────────────────────
@router.post(
    "/search",
    response_model=AgentResponse,
    summary="Búsqueda por lenguaje natural",
    description=(
        "Recibe una consulta en lenguaje natural y la procesa con el agente IA. "
        "El agente decide qué herramienta usar y retorna la respuesta más los "
        "metadatos de razonamiento (herramienta usada, parámetros, resultados)."
    ),
)
def search(request: SearchRequest) -> AgentResponse:
    """
    Endpoint principal: pasa la consulta del usuario al loop del agente.

    El agente:
    1. Analiza la intención del usuario
    2. Elige la herramienta correcta (search_properties, get_property_detail, get_stats)
    3. Ejecuta la herramienta con los parámetros inferidos
    4. Genera una respuesta en lenguaje natural
    """
    try:
        result = run_agent(request.query)
        return result
    except Exception as e:
        # Cualquier error del agente (timeout, API key inválida, etc.) se convierte
        # en una respuesta HTTP 500 con el mensaje descriptivo
        raise HTTPException(status_code=500, detail=str(e))


# ── GET /api/properties/{id} ───────────────────────────────────────────────────
@router.get(
    "/properties/{property_id}",
    response_model=PropertyResponse,
    summary="Detalle de propiedad",
    description="Retorna todos los campos de una propiedad dado su ID numérico.",
)
def get_property(
    property_id: int,
    db: Session = Depends(get_db),
) -> PropertyResponse:
    """
    Endpoint de detalle de propiedad.
    También está expuesto como herramienta al agente (get_property_detail).
    """
    prop = get_property_detail(db, id=property_id)
    if prop is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró ninguna propiedad con id={property_id}.",
        )
    return prop


# ── GET /api/stats ─────────────────────────────────────────────────────────────
@router.get(
    "/stats",
    response_model=StatsResponse,
    summary="Estadísticas del catálogo",
    description=(
        "Retorna estadísticas agregadas: precio promedio, conteo por tipo, "
        "rangos de precio. Acepta filtros opcionales por tipo y ubicación."
    ),
)
def get_statistics(
    tipo: str | None = Query(None, description="Filtrar por tipo: casa, departamento, terreno, oficina"),
    ubicacion: str | None = Query(None, description="Filtrar por zona/ubicación parcial"),
    db: Session = Depends(get_db),
) -> StatsResponse:
    """
    Endpoint de estadísticas.
    También está expuesto como herramienta al agente (get_stats).
    """
    stats = get_stats(db, tipo=tipo, ubicacion=ubicacion)
    return stats


# ── GET /images/{filename} ─────────────────────────────────────────────────────
@router.get(
    "/images/{filename}",
    summary="Servir imagen de propiedad",
    description="Sirve la imagen de una propiedad desde el volumen montado.",
    include_in_schema=False,  # No mostrar en Swagger (endpoint de assets)
)
def serve_image(filename: str):
    """
    Sirve archivos de imagen desde el directorio /app/images (montado via Docker volume).

    Las imágenes se referencian en la DB como '/images/1.jpg' etc.
    El frontend las carga con lazy load (<img loading="lazy" src="/images/1.jpg">).
    """
    # Evitar path traversal: solo nombres de archivo simples
    if "/" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Nombre de archivo inválido.")

    file_path = os.path.join(IMAGES_DIR, filename)
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail=f"Imagen '{filename}' no encontrada.")

    return FileResponse(file_path)
