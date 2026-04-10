"""
llm_service.py
--------------
Servicio del Agente IA con Tool Calling (OpenAI)

Este módulo implementa el loop de tool calling del agente:
1. Recibe la consulta del usuario en lenguaje natural
2. La envía a OpenAI con las herramientas definidas
3. Si el LLM decide usar una herramienta, la ejecuta y devuelve el resultado
4. Repite hasta que el LLM genera una respuesta final en texto
5. Retorna la respuesta más los metadatos de razonamiento

Patrón idéntico al agente de Guatemalia (Alleria), adaptado para
propiedades inmobiliarias con base de datos MySQL.
"""

import json
import os
from typing import Any

from openai import OpenAI, APITimeoutError, APIConnectionError, APIStatusError

from app.models import AgentResponse
from app.database import SessionLocal
from app.tools.search_properties import search_properties
from app.tools.get_property_detail import get_property_detail
from app.tools.get_stats import get_stats

# ── Cliente OpenAI ─────────────────────────────────────────────────────────────
# La API key se lee del entorno (variable OPENAI_API_KEY en .env o Docker)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Modelo a usar. gpt-4o-mini es económico y suficiente para tool calling
MODEL = "gpt-4o-mini"

# Timeout máximo en segundos para una llamada al LLM
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))

# ── Prompt de sistema ──────────────────────────────────────────────────────────
SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Eres un asistente experto en bienes raíces de Ciudad de Guatemala "
        "que trabaja para Desarrollos Palo Blanco. "
        "Tu objetivo es ayudar a los usuarios a encontrar propiedades usando "
        "las herramientas disponibles. "
        "Siempre responde en español, de forma amable y profesional. "
        "Cuando encuentres propiedades, menciona las más relevantes con su precio en Quetzales (GTQ). "
        "Si no hay resultados, sugiere al usuario ampliar los criterios de búsqueda. "
        "Nunca inventes propiedades; solo usa los datos que devuelven las herramientas. "
        "IMPORTANTE: Cuando el usuario pida ver todas las propiedades, el catálogo completo, "
        "o no especifique ningún filtro, SIEMPRE llama a search_properties sin parámetros "
        "para mostrar todo el inventario disponible. Nunca rechaces mostrar el catálogo."
    ),
}

# ── Definición de herramientas (Tool Calling) ──────────────────────────────────
# Cada herramienta tiene: nombre, descripción y esquema de parámetros JSON.
# El LLM analiza estos contratos para decidir qué herramienta invocar.
TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "search_properties",
            "description": (
                "Busca propiedades inmobiliarias en la base de datos aplicando filtros opcionales. "
                "Úsala cuando el usuario quiera encontrar propiedades con características específicas "
                "(tipo, precio, habitaciones, zona, área). Todos los parámetros son opcionales."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "tipo": {
                        "type": "string",
                        "enum": ["casa", "departamento", "terreno", "oficina"],
                        "description": "Tipo de propiedad a buscar",
                    },
                    "precio_min": {
                        "type": "number",
                        "description": "Precio mínimo en Quetzales (GTQ)",
                    },
                    "precio_max": {
                        "type": "number",
                        "description": "Precio máximo en Quetzales (GTQ)",
                    },
                    "habitaciones": {
                        "type": "integer",
                        "description": "Número exacto de habitaciones requeridas",
                    },
                    "ubicacion": {
                        "type": "string",
                        "description": "Zona o sector de Ciudad de Guatemala, p. ej. 'Zona 10', 'Cayalá'",
                    },
                    "area_min": {
                        "type": "number",
                        "description": "Área mínima en metros cuadrados",
                    },
                    "banos_min": {
                        "type": "integer",
                        "description": "Número mínimo de baños",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_property_detail",
            "description": (
                "Retorna todos los detalles de una propiedad específica dado su ID. "
                "Úsala cuando el usuario pida información completa de una propiedad concreta, "
                "por ejemplo: 'Dame el detalle de la propiedad 7'."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "ID numérico de la propiedad",
                    },
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_stats",
            "description": (
                "Genera estadísticas del inventario: precio promedio, conteo por tipo, rangos de precio. "
                "Úsala cuando el usuario pregunte por estadísticas, promedios o comparaciones, "
                "por ejemplo: '¿Cuántas propiedades hay en Zona 15?' o 'Precio promedio de terrenos'."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "tipo": {
                        "type": "string",
                        "enum": ["casa", "departamento", "terreno", "oficina"],
                        "description": "Filtrar estadísticas por tipo de propiedad (opcional)",
                    },
                    "ubicacion": {
                        "type": "string",
                        "description": "Filtrar estadísticas por zona/ubicación (opcional)",
                    },
                },
                "required": [],
            },
        },
    },
]


# ── Validación de parámetros ───────────────────────────────────────────────────
def _validate_params(tool_name: str, args: dict) -> str | None:
    """
    Valida los parámetros antes de ejecutar una herramienta.

    Returns:
        Mensaje de error si hay un parámetro inválido, None si todo está bien.
    """
    if tool_name == "search_properties":
        if "precio_min" in args and args["precio_min"] < 0:
            return "precio_min no puede ser negativo."
        if "precio_max" in args and args["precio_max"] < 0:
            return "precio_max no puede ser negativo."
        if "precio_min" in args and "precio_max" in args:
            if args["precio_min"] > args["precio_max"]:
                return "precio_min no puede ser mayor que precio_max."
        if "habitaciones" in args and args["habitaciones"] < 0:
            return "habitaciones no puede ser negativo."
        if "area_min" in args and args["area_min"] < 0:
            return "area_min no puede ser negativo."
        if "banos_min" in args and args["banos_min"] < 0:
            return "banos_min no puede ser negativo."
        tipos_validos = {"casa", "departamento", "terreno", "oficina"}
        if "tipo" in args and args["tipo"] not in tipos_validos:
            return f"tipo '{args['tipo']}' no reconocido. Válidos: {', '.join(tipos_validos)}."

    if tool_name == "get_property_detail":
        if "id" not in args:
            return "El parámetro 'id' es requerido."
        try:
            id_val = int(args["id"])
            if id_val <= 0:
                return "El id debe ser un entero positivo."
        except (ValueError, TypeError):
            return f"El id '{args['id']}' no es un número entero válido."

    return None  # Sin errores


# ── Ejecución de herramientas ──────────────────────────────────────────────────
def execute_tool(tool_name: str, args: dict) -> Any:
    """
    Despacha la ejecución de la herramienta solicitada por el LLM.

    Manejo de errores:
    - Herramienta desconocida → dict de error
    - Parámetros inválidos    → dict de error (validado antes de ejecutar)
    - Excepción en DB         → dict de error con mensaje descriptivo
    - Sin resultados          → lista vacía (el agente lo comunica en lenguaje natural)

    Args:
        tool_name: Nombre de la herramienta (debe coincidir con TOOLS arriba).
        args:      Diccionario de parámetros parseados del JSON del LLM.

    Returns:
        Resultado de la herramienta (list, dict) o dict de error.
    """
    # 1. Verificar que la herramienta existe
    tool_names = {t["function"]["name"] for t in TOOLS}
    if tool_name not in tool_names:
        return {"error": f"Herramienta '{tool_name}' no reconocida. Herramientas disponibles: {', '.join(tool_names)}."}

    # 2. Validar parámetros antes de tocar la DB
    validation_error = _validate_params(tool_name, args)
    if validation_error:
        return {"error": f"Parámetros inválidos: {validation_error}"}

    # 3. Abrir sesión DB y ejecutar
    db = SessionLocal()
    try:
        if tool_name == "search_properties":
            return search_properties(db, **args)

        if tool_name == "get_property_detail":
            result = get_property_detail(db, id=int(args["id"]))
            if result is None:
                return {"error": f"No se encontró ninguna propiedad con id={args['id']}."}
            return result

        if tool_name == "get_stats":
            return get_stats(db, **args)

    except Exception as e:
        return {"error": f"Error al ejecutar la herramienta '{tool_name}': {str(e)}"}
    finally:
        db.close()


# ── Loop principal del agente ──────────────────────────────────────────────────
def run_agent(user_query: str) -> AgentResponse:
    """
    Ejecuta el loop de tool calling del agente.

    Flujo:
    1. Construye los mensajes iniciales (system prompt + consulta del usuario)
    2. Llama a OpenAI con las herramientas definidas
    3. Si el LLM responde con tool_calls → ejecuta la herramienta y agrega el resultado
    4. Repite el loop hasta que el LLM genera una respuesta final en texto
    5. Retorna AgentResponse con la respuesta + metadatos de razonamiento

    Args:
        user_query: Consulta del usuario en lenguaje natural.

    Returns:
        AgentResponse con answer, tool_used, tool_params y results.

    Raises:
        Exception: Propagada con mensaje descriptivo si el LLM no responde.
    """
    # Historial de mensajes para esta sesión (sin persistencia entre peticiones)
    messages: list[dict] = [
        SYSTEM_PROMPT,
        {"role": "user", "content": user_query},
    ]

    # Metadatos de razonamiento que exponemos al frontend
    last_tool_used: str | None = None
    last_tool_params: dict | None = None
    # accumulated_results: acumula resultados de TODAS las tool calls del loop
    # (el LLM puede llamar search_properties varias veces, ej: una por Zona 9
    #  y otra por Zona 10 — todas deben llegar al frontend)
    accumulated_results: list = []

    # Límite de iteraciones para evitar loops infinitos
    MAX_ITERATIONS = 10
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        # ── Llamada al LLM ────────────────────────────────────────────────────
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",   # El LLM decide si usa herramienta o responde
                timeout=LLM_TIMEOUT,
            )
        except APITimeoutError:
            raise Exception(
                f"El servicio de IA no respondió en {LLM_TIMEOUT} segundos. "
                "Por favor intenta de nuevo."
            )
        except APIConnectionError as e:
            raise Exception(f"Error de conexión con el servicio de IA: {str(e)}")
        except APIStatusError as e:
            raise Exception(f"Error de la API de IA (HTTP {e.status_code}): {e.message}")

        msg = response.choices[0].message

        # Agregamos la respuesta del asistente al historial
        # (necesario para que el LLM recuerde qué herramientas ya llamó)
        messages.append(msg.model_dump(exclude_unset=True))

        # ── ¿Respuesta final? ─────────────────────────────────────────────────
        if not msg.tool_calls:
            # El LLM generó texto final — terminamos el loop
            return AgentResponse(
                answer=msg.content or "No tengo información sobre esa consulta.",
                tool_used=last_tool_used,
                tool_params=last_tool_params,
                # Retornamos todos los resultados acumulados de las tool calls
                results=accumulated_results if accumulated_results else None,
            )

        # ── Ejecutar herramientas solicitadas ─────────────────────────────────
        for tool_call in msg.tool_calls:
            tool_name = tool_call.function.name
            try:
                tool_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                tool_args = {}

            # Guardamos los metadatos de la última herramienta invocada
            last_tool_used = tool_name
            last_tool_params = tool_args

            # Ejecutamos la herramienta
            tool_result = execute_tool(tool_name, tool_args)

            # Acumulamos resultados: si la herramienta devuelve una lista
            # (search_properties), la extendemos. Si devuelve un dict
            # (get_property_detail, get_stats, o un error), lo añadimos.
            if isinstance(tool_result, list):
                accumulated_results.extend(tool_result)
            elif isinstance(tool_result, dict) and "error" not in tool_result:
                accumulated_results.append(tool_result)

            # Agregamos el resultado al historial para que el LLM lo vea
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result, ensure_ascii=False),
            })

        # El loop continúa: el LLM verá el resultado y generará su respuesta

    # Si llegamos aquí, superamos el límite de iteraciones
    raise Exception("El agente superó el número máximo de iteraciones. Por favor intenta de nuevo.")
