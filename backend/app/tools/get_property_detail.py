"""
tools/get_property_detail.py
-----------------------------
Herramienta del agente: get_property_detail

Retorna todos los campos de una propiedad específica dado su ID.
Se activa cuando el usuario pide información detallada de una propiedad
concreta, por ejemplo: "Dame los detalles de la propiedad 7".

Seguridad: parámetro :id enlazado — no hay riesgo de inyección SQL.
"""

from sqlalchemy.orm import Session
from sqlalchemy import text


def get_property_detail(db: Session, id: int) -> dict | None:
    """
    Busca una propiedad por su ID primario.

    Args:
        db: Sesión SQLAlchemy activa.
        id: ID numérico de la propiedad (INTEGER).

    Returns:
        Dict con todos los campos de la propiedad, o None si no existe.
    """
    sql = text("""
        SELECT
            id, titulo, descripcion, tipo, precio,
            habitaciones, banos, area_m2,
            ubicacion, fecha_publicacion, imagen
        FROM propiedades
        WHERE id = :id
        LIMIT 1
    """)

    result = db.execute(sql, {"id": id})
    row = result.mappings().first()

    if row is None:
        return None

    return {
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
