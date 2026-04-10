"""
tools/get_stats.py
------------------
Herramienta del agente: get_stats

Genera estadísticas agregadas del catálogo de propiedades.
Se activa cuando el usuario pregunta por precios promedio, conteos
o comparaciones entre tipos de propiedad o zonas.

Ejemplos de activación:
- "¿Cuántas propiedades hay en Zona 15?"
- "Precio promedio de terrenos"
- "¿Qué tipo de propiedad es más caro en promedio?"

Seguridad: parámetros enlazados para filtros opcionales.
"""

from sqlalchemy.orm import Session
from sqlalchemy import text


def get_stats(
    db: Session,
    tipo: str | None = None,
    ubicacion: str | None = None,
) -> dict:
    """
    Calcula estadísticas del inventario de propiedades.

    Args:
        db:       Sesión SQLAlchemy activa.
        tipo:     Filtrar por tipo de propiedad (opcional).
        ubicacion: Filtrar por zona/ubicación parcial (opcional).

    Returns:
        Dict con:
        - resumen: estadísticas globales (o filtradas) de precio y conteo
        - por_tipo: desglose de precio promedio y conteo por cada tipo
        - precio_min / precio_max: rangos del inventario filtrado
    """
    # ── Filtros opcionales ────────────────────────────────────────────────────
    conditions = []
    params: dict = {}

    if tipo:
        conditions.append("tipo = :tipo")
        params["tipo"] = tipo.lower()

    if ubicacion:
        conditions.append("ubicacion LIKE :ubicacion")
        params["ubicacion"] = f"%{ubicacion}%"

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    # ── Estadísticas globales (con filtros) ───────────────────────────────────
    sql_resumen = text(f"""
        SELECT
            COUNT(*)            AS total,
            AVG(precio)         AS precio_promedio,
            MIN(precio)         AS precio_minimo,
            MAX(precio)         AS precio_maximo,
            AVG(area_m2)        AS area_promedio,
            AVG(habitaciones)   AS habitaciones_promedio
        FROM propiedades
        {where_clause}
    """)

    row_resumen = db.execute(sql_resumen, params).mappings().first()

    # ── Desglose por tipo (con filtros de ubicación si aplica) ────────────────
    # Nota: si ya filtramos por tipo, el desglose aún es útil (muestra solo ese tipo)
    sql_por_tipo = text(f"""
        SELECT
            tipo,
            COUNT(*)        AS total,
            AVG(precio)     AS precio_promedio,
            MIN(precio)     AS precio_minimo,
            MAX(precio)     AS precio_maximo
        FROM propiedades
        {where_clause}
        GROUP BY tipo
        ORDER BY precio_promedio DESC
    """)

    rows_tipo = db.execute(sql_por_tipo, params).mappings().all()

    # ── Construcción de la respuesta ──────────────────────────────────────────
    return {
        "filtros_aplicados": {
            "tipo":      tipo,
            "ubicacion": ubicacion,
        },
        "resumen": {
            "total_propiedades":      int(row_resumen["total"]) if row_resumen["total"] else 0,
            "precio_promedio_gtq":    round(float(row_resumen["precio_promedio"]), 2) if row_resumen["precio_promedio"] else 0,
            "precio_minimo_gtq":      float(row_resumen["precio_minimo"]) if row_resumen["precio_minimo"] else 0,
            "precio_maximo_gtq":      float(row_resumen["precio_maximo"]) if row_resumen["precio_maximo"] else 0,
            "area_promedio_m2":       round(float(row_resumen["area_promedio"]), 2) if row_resumen["area_promedio"] else None,
            "habitaciones_promedio":  round(float(row_resumen["habitaciones_promedio"]), 1) if row_resumen["habitaciones_promedio"] else None,
        },
        "por_tipo": [
            {
                "tipo":             row["tipo"],
                "total":            int(row["total"]),
                "precio_promedio":  round(float(row["precio_promedio"]), 2),
                "precio_minimo":    float(row["precio_minimo"]),
                "precio_maximo":    float(row["precio_maximo"]),
            }
            for row in rows_tipo
        ],
    }
