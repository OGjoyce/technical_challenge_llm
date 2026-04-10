"""
tools/search_properties.py
--------------------------
Herramienta del agente: search_properties

Busca propiedades en la base de datos aplicando filtros opcionales.
Es la herramienta más utilizada: se activa cuando el usuario describe
propiedades que quiere encontrar (tipo, precio, habitaciones, zona, etc.).

Todos los parámetros son opcionales; si el usuario no especifica alguno,
simplemente no se aplica ese filtro en la consulta SQL.

Seguridad: usa parámetros enlazados (:param) — NUNCA concatena strings
directamente en el SQL, eliminando riesgo de inyección SQL.
"""

from sqlalchemy.orm import Session
from sqlalchemy import text


def search_properties(
    db: Session,
    tipo: str | None = None,
    precio_min: float | None = None,
    precio_max: float | None = None,
    habitaciones: int | None = None,
    ubicacion: str | None = None,
    area_min: float | None = None,
    banos_min: int | None = None,
) -> list[dict]:
    """
    Ejecuta una búsqueda parametrizada de propiedades.

    Args:
        db:           Sesión SQLAlchemy activa.
        tipo:         Tipo de propiedad ('casa', 'departamento', 'terreno', 'oficina').
        precio_min:   Precio mínimo en GTQ.
        precio_max:   Precio máximo en GTQ.
        habitaciones: Número exacto de habitaciones requeridas.
        ubicacion:    Texto parcial de ubicación (búsqueda LIKE).
        area_min:     Área mínima en m².
        banos_min:    Número mínimo de baños.

    Returns:
        Lista de dicts con todos los campos de cada propiedad encontrada.
    """
    # ── Construcción dinámica del WHERE ───────────────────────────────────────
    conditions = []
    params: dict = {}

    if tipo:
        conditions.append("tipo = :tipo")
        params["tipo"] = tipo.lower()

    if precio_min is not None:
        conditions.append("precio >= :precio_min")
        params["precio_min"] = precio_min

    if precio_max is not None:
        conditions.append("precio <= :precio_max")
        params["precio_max"] = precio_max

    if habitaciones is not None:
        conditions.append("habitaciones = :habitaciones")
        params["habitaciones"] = habitaciones

    if ubicacion:
        # LIKE para coincidencia parcial, p. ej. "zona 10" encuentra "Zona 10, Ciudad de Guatemala"
        conditions.append("ubicacion LIKE :ubicacion")
        params["ubicacion"] = f"%{ubicacion}%"

    if area_min is not None:
        conditions.append("area_m2 >= :area_min")
        params["area_min"] = area_min

    if banos_min is not None:
        conditions.append("banos >= :banos_min")
        params["banos_min"] = banos_min

    # ── Construcción de la query final ────────────────────────────────────────
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = text(f"""
        SELECT
            id, titulo, descripcion, tipo, precio,
            habitaciones, banos, area_m2,
            ubicacion, fecha_publicacion, imagen
        FROM propiedades
        {where_clause}
        ORDER BY precio ASC
        LIMIT 50
    """)

    # ── Ejecución y conversión a lista de dicts ───────────────────────────────
    result = db.execute(sql, params)
    rows = result.mappings().all()

    return [
        {
            "id":                 row["id"],
            "titulo":             row["titulo"],
            "descripcion":        row["descripcion"],
            "tipo":               row["tipo"],
            "precio":             float(row["precio"]),
            "habitaciones":       row["habitaciones"],
            "banos":              row["banos"],
            "area_m2":            float(row["area_m2"]) if row["area_m2"] else None,
            "ubicacion":          row["ubicacion"],
            "fecha_publicacion":  str(row["fecha_publicacion"]) if row["fecha_publicacion"] else None,
            "imagen":             row["imagen"],
        }
        for row in rows
    ]
