# ── Palo Blanco — Backend Dockerfile ──────────────────────────────────────────
# Imagen base: Python 3.12 slim (menor tamaño, sin extras innecesarios)
FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos solo requirements.txt primero para aprovechar la caché de Docker:
# Si el código cambia pero requirements.txt no, esta capa no se reconstruye.
COPY requirements.txt .

# Instalamos dependencias Python sin caché de pip (reduce tamaño de imagen)
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código fuente
COPY . .

# Puerto en el que Uvicorn escuchará dentro del contenedor
EXPOSE 8000

# Comando de arranque: Uvicorn como servidor ASGI
# --host 0.0.0.0  → escucha en todas las interfaces (necesario en Docker)
# --port 8000     → puerto interno del contenedor
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
