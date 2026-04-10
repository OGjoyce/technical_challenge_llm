# Desarrollos Palo Blanco — Buscador Inteligente de Propiedades

Aplicación web Full Stack para búsqueda de propiedades inmobiliarias en Ciudad de Guatemala usando lenguaje natural. Un agente IA con tool calling (OpenAI) interpreta las consultas del usuario y decide qué operación ejecutar.

---

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Frontend | Vue 3, Pinia, Tailwind CSS, Vite |
| Backend | Python 3.12, FastAPI, SQLAlchemy |
| Base de datos | MySQL 8.0 |
| IA | OpenAI API (gpt-4o-mini), tool calling nativo |
| Orquestación | Docker + Docker Compose |

---

## Prerrequisitos

- [Docker](https://docs.docker.com/get-docker/) ≥ 24
- [Docker Compose](https://docs.docker.com/compose/) v2 (incluido en Docker Desktop)
- Una **API Key de OpenAI** — obtenla en [platform.openai.com/api-keys](https://platform.openai.com/api-keys)

---

## Instrucciones de Inicio

```bash
# 1. Clonar / descargar el proyecto
cd technical_challenge_llm

# 2. Crear el archivo de variables de entorno
cp .env.example .env

# 3. Abrir .env y pegar tu API Key de OpenAI
#    OPENAI_API_KEY=sk-proj-...tu_key_real...

# 4. Construir e iniciar todos los contenedores
docker compose up --build

# Espera hasta ver en los logs:
#   ✓ Conexión a MySQL exitosa
#   Uvicorn running on http://0.0.0.0:8000

# 5. Abrir en el navegador
#    Frontend: http://localhost:8090
#    Swagger:  http://localhost:8002/docs
```

> **Primera vez:** MySQL tarda ~20-30 segundos en inicializar y cargar los datos de prueba. El backend espera automáticamente gracias al healthcheck de Docker.

---

## Ejemplos de Búsquedas

Cada consulta activa una herramienta diferente del agente:

| Consulta | Herramienta | Parámetros clave |
|----------|-------------|-----------------|
| `Casas de 3 habitaciones en Zona 10` | `search_properties` | tipo=casa, habitaciones=3, ubicacion="zona 10" |
| `Departamentos de menos de Q1,200,000` | `search_properties` | tipo=departamento, precio_max=1200000 |
| `¿Cuántas propiedades hay en Zona 15?` | `get_stats` | ubicacion="zona 15" |
| `Dame el detalle de la propiedad número 7` | `get_property_detail` | id=7 |
| `Precio promedio de terrenos en venta` | `get_stats` | tipo=terreno |
| `Casas con más de 150 m² y más de 2 baños` | `search_properties` | tipo=casa, area_min=150, banos_min=2 |
| `Propiedades de lujo en Cayalá o Muxbal` | `search_properties` | ubicacion="cayalá" / "muxbal" |

---

## Herramientas del Agente

### `search_properties`
Busca propiedades aplicando filtros opcionales.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `tipo` | string | `casa`, `departamento`, `terreno`, `oficina` |
| `precio_min` | number | Precio mínimo en GTQ |
| `precio_max` | number | Precio máximo en GTQ |
| `habitaciones` | integer | Número exacto de habitaciones |
| `ubicacion` | string | Zona o sector (búsqueda parcial) |
| `area_min` | number | Área mínima en m² |
| `banos_min` | integer | Número mínimo de baños |

### `get_property_detail`
Retorna todos los campos de una propiedad específica.

| Parámetro | Tipo | Requerido |
|-----------|------|-----------|
| `id` | integer | ✓ |

### `get_stats`
Estadísticas agregadas: precio promedio, conteo por tipo, rangos.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `tipo` | string | Filtrar por tipo (opcional) |
| `ubicacion` | string | Filtrar por zona (opcional) |

---

## Arquitectura

```
Browser (localhost:8090)
    │
    │ HTTP (Vue 3 + Axios)
    ▼
[pb_frontend] — Vite preview (port 8080 interno → 8090 host)
    │
    │ /api/* y /images/* proxied → backend:8000
    │ (via vite.config.js preview.proxy)
    │ (Docker DNS: "backend" → IP de pb_backend en palo-blanco-net)
    ▼
[pb_backend] — FastAPI + Uvicorn (port 8000 interno → 8002 host)
    │                    │
    │ POST /api/search   │ SELECT (SQLAlchemy)
    │                    ▼
    │             [pb_mysql] — MySQL 8.0 (port 3306 interno → 3307 host)
    │
    │ OpenAI API (HTTPS, cloud)
    ▼
  OpenAI gpt-4o-mini — Tool Calling
```

**Red Docker:** Los tres contenedores comparten `palo-blanco-net` (bridge). Docker resuelve los nombres de servicio como hostnames dentro de esta red.

---

## Puertos

| Servicio | Puerto interno | Puerto en host | URL |
|----------|---------------|----------------|-----|
| Frontend | 8080 | **8090** | http://localhost:8090 |
| Backend | 8000 | **8002** | http://localhost:8002/docs |
| MySQL | 3306 | **3307** | `localhost:3307` |

---

## Estructura del Proyecto

```
technical_challenge_llm/
├── images/                    ← Imágenes de propiedades (1.jpg–15.jpg)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SearchBar.vue          ← Buscador con chips rápidos
│   │   │   ├── PropertyCard.vue       ← Card con lazy load de imagen
│   │   │   └── AgentReasoningPanel.vue ← Panel de razonamiento del agente
│   │   ├── stores/
│   │   │   └── search.js              ← Estado global Pinia
│   │   └── App.vue                    ← Layout principal + historial
│   ├── vite.config.js                 ← Proxy /api y /images
│   └── tailwind.config.js             ← Colores Palo Blanco
├── backend/
│   ├── app/
│   │   ├── llm_service.py             ← Loop de tool calling del agente
│   │   ├── tools/                     ← Herramientas del agente
│   │   ├── routes.py                  ← Endpoints REST
│   │   └── main.py                    ← App FastAPI
│   └── persistencia/
│       ├── schema.sql                 ← DDL de la tabla propiedades
│       └── seed_data.sql              ← 15 propiedades de ejemplo
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Troubleshooting

**El backend dice "Error de conexión a MySQL"**
MySQL tarda en inicializar. Espera 30 segundos y el healthcheck reiniciará el backend automáticamente. También puedes hacer `docker compose restart backend`.

**"OPENAI_API_KEY not found" o error 401**
Verifica que en tu `.env` la clave comienza con `sk-` y no tiene espacios. Luego haz `docker compose down && docker compose up`.

**Las imágenes no cargan (ícono roto)**
El volumen de imágenes usa la ruta relativa `./images`. Asegúrate de correr `docker compose up` desde la carpeta raíz del proyecto donde está la carpeta `images/`.

**Puerto 8090 o 8002 ocupado**
Cambia el puerto en `docker-compose.yml`: `"8091:8080"` para el frontend o `"8003:8000"` para el backend.

**Reconstruir desde cero (limpiar DB)**
```bash
docker compose down -v   # -v elimina el volumen mysql_data
docker compose up --build
```
