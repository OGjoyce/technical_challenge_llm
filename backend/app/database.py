"""
database.py
-----------
Configura la conexión a MySQL usando SQLAlchemy.

Responsabilidades:
- Leer variables de entorno (DB_HOST, DB_USER, DB_PASSWORD, DB_NAME)
- Crear el engine de SQLAlchemy con pool de conexiones
- Exponer get_db() para ser usado como dependencia en rutas FastAPI
  o llamado directamente desde las herramientas del agente
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv

# Cargamos las variables del .env (solo relevante cuando se corre localmente sin Docker)
load_dotenv()

# ── Construcción de la URL de conexión ─────────────────────────────────────────
DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_USER     = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "apppass")
DB_NAME     = os.getenv("DB_NAME", "propiedades_db")
DB_PORT     = int(os.getenv("DB_PORT", "3306"))

# pymysql como driver para MySQL (no requiere dependencias C)
DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

# ── Engine con pool de conexiones ──────────────────────────────────────────────
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=5,
    max_overflow=10,
    # Fuerza utf8mb4 en cada conexión para evitar doble-encoding de caracteres
    # especiales del español (á, é, ó, ú, ñ, ü)
    connect_args={"charset": "utf8mb4"},
)

# ── Fábrica de sesiones ────────────────────────────────────────────────────────
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,   # Usamos transacciones explícitas
    autoflush=False,
)


def get_db() -> Session:
    """
    Generador de sesión de base de datos.

    Uso como dependencia FastAPI:
        @router.get("/ruta")
        def mi_ruta(db: Session = Depends(get_db)):
            ...

    Uso directo desde herramientas del agente:
        db = next(get_db())
        try:
            ...
        finally:
            db.close()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_connection() -> bool:
    """Prueba la conexión a la base de datos. Usada al iniciar la app."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"[DATABASE] Error de conexión: {e}")
        return False
