# Dropshipping Opportunity Platform

Detecta y rankea los productos más vendidos para decidir qué ofrecer en dropshipping en Colombia.

## Componentes

| Módulo | Qué hace | Puerto |
|---|---|---|
| `api/` | FastAPI — scraper, rankings, CSV, historial | 8000 |
| `scraper/` | Amazon Best Sellers + Google Trends Colombia | — |
| `pricer/` | Calcula precios con margen configurable | — |
| `web/` | Next.js — tienda + panel de ranking | 3000 |
| `db/` | SQLite (dev) con schema v2 | — |

## Requisitos

- Python 3.12
- Node.js 18+
- Windows / macOS / Linux

## Inicio rápido

### 1. Instalar dependencias Python

```powershell
pip install -r scraper/requirements.txt
pip install -r api/requirements.txt
pip install pytrends
```

### 2. Levantar la API (arranca el scraper automáticamente)

```powershell
# Desde la raíz del proyecto
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

El scraper corre en background al arrancar. Llena la DB con productos de Amazon y tendencias de Google Trends Colombia.

### 3. Levantar la web

```powershell
cd web
npm install
npm run dev
```

Abre [http://localhost:3000](http://localhost:3000)

### 4. Scraper manual (opcional)

```powershell
# Solo Amazon, categoría electrónica, 2 páginas
python -m scraper.runner --sources amazon --categories electronics --pages 2

# Amazon + Google Trends, múltiples categorías
python -m scraper.runner --sources amazon,google_trends --categories electronics,home,beauty,sports --pages 2
```

## Endpoints API

| Endpoint | Qué hace |
|---|---|
| `GET /rankings` | Ranking por opp_score, con filtros y búsqueda |
| `GET /export/csv` | Exporta resultados a CSV |
| `GET /products/{id}/history` | Historial de snapshots de un producto |
| `GET /stats` | Totales por fuente |
| `POST /scrape` | Lanza scrape manual en background |

### Parámetros de /rankings

| Parámetro | Tipo | Descripción |
|---|---|---|
| `q` | string | Búsqueda por nombre |
| `category` | string | electronics, home, beauty, sports, etc. |
| `source` | string | amazon, google_trends |
| `item_type` | string | product, service |
| `min_price` / `max_price` | float | Rango de precio en COP |
| `limit` / `offset` | int | Paginación |

## Puntaje de oportunidad (opp_score)

Fórmula documentada en `scraper/opp_score.py`. Escala 0–100, compuesto por:

| Componente | Peso | Dato |
|---|---|---|
| Demanda normalizada | 40% | sold_quantity (ML) / trend index (GT) |
| Tendencia reciente | 20% | Pendiente últimas semanas (GT) |
| Margen estimado | 25% | (precio_venta - costo) / precio_venta |
| Calificación | 15% | rating / 5.0 |

Todo lo calculado está marcado como **estimado** en la UI.

## Fuentes

| Fuente | Método | Estado |
|---|---|---|
| Amazon Best Sellers | HTML scraping (httpx + BeautifulSoup) | Activo |
| Google Trends Colombia | pytrends | Activo |
| Mercado Libre API | API pública | Bloqueado (403 desde servidor) |
