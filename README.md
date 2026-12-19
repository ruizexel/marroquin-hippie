# Dropshipping Platform

Plataforma propia de dropshipping: scraper de productos top, pricer con márgenes configurables, y storefront web.

## Componentes

| Módulo | Descripción | Puerto |
|--------|-------------|--------|
| `api/` | FastAPI — orquesta todo | 8000 |
| `scraper/` | Extrae productos más vendidos | — |
| `pricer/` | Calcula precios competitivos | — |
| `web/` | Next.js storefront | 3000 |
| `db/` | SQLite (dev) / PostgreSQL (prod) | — |

## Inicio rápido

```bash
# Backend
cd api && pip install -r requirements.txt
uvicorn main:app --reload

# Web
cd web && npm install && npm run dev
```

## Fuentes de scraping (configurables)

- AliExpress (top sellers por categoría)
- Amazon Best Sellers
- Extensible vía `scraper/sources/`

## Flujo

```
Scraper → DB → Pricer → DB → API → Web
```
