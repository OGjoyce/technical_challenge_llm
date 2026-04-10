"""
models.py
---------
Modelos Pydantic para validación de entrada y salida de la API.

Pydantic garantiza que los datos que entran y salen de los endpoints
tengan el tipo correcto, y genera automáticamente el esquema OpenAPI
que aparece en /docs (Swagger UI).
"""

from pydantic import BaseModel, Field
from typing import Any


class SearchRequest(BaseModel):
    """
    Cuerpo del POST /api/search.
    El usuario envía su consulta en lenguaje natural.
    """
    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Consulta en lenguaje natural, p. ej. 'Casas de 3 habitaciones en Zona 10'",
        examples=["Casas de 3 habitaciones en Zona 10"],
    )


class AgentResponse(BaseModel):
    """
    Respuesta del agente al endpoint POST /api/search.

    Contiene tanto la respuesta en texto natural (answer) como
    los metadatos de razonamiento (tool_used, tool_params, results)
    para mostrar en el panel de razonamiento del frontend.
    """
    answer: str = Field(description="Respuesta en lenguaje natural generada por el LLM")
    tool_used: str | None = Field(None, description="Nombre de la herramienta que el agente invocó")
    tool_params: dict[str, Any] | None = Field(None, description="Parámetros con los que se invocó la herramienta")
    results: list[dict[str, Any]] | None = Field(None, description="Resultados crudos devueltos por la herramienta")


class PropertyResponse(BaseModel):
    """Esquema de una propiedad individual para GET /api/properties/{id}."""
    id: int
    titulo: str
    descripcion: str | None
    tipo: str
    precio: float
    habitaciones: int | None
    banos: int | None
    area_m2: float | None
    ubicacion: str | None
    fecha_publicacion: str | None
    imagen: str | None


class StatsResponse(BaseModel):
    """Respuesta de GET /api/stats."""
    filtros_aplicados: dict[str, Any]
    resumen: dict[str, Any]
    por_tipo: list[dict[str, Any]]
