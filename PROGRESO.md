# PROGRESO

## Estado general
✅ OBJETIVO COMPLETADO — Ciclo 2

## Funcionalidades

| # | Funcionalidad | Estado |
|---|---|---|
| 1 | Recolección ≥ 2 fuentes | ✅ Amazon HTML + Google Trends Colombia |
| 2 | Datos por ítem completos | ✅ nombre, tipo, categoría, precio COP, demanda, calificación, enlace, fuente, fecha |
| 3 | Puntaje oportunidad 0–100 | ✅ Fórmula documentada en `scraper/opp_score.py` |
| 4 | Panel ranking + búsqueda + filtros | ✅ `/rankings` — q, categoría, fuente, tipo, precio min/max |
| 5 | Historial de datos | ✅ `trend_snapshots` + sparkline por producto |
| 6 | Exportación CSV | ✅ `GET /export/csv` |

## Datos en DB (ciclo 2)

| Fuente | Ítems | Categorías |
|---|---|---|
| Amazon | 416 | electronics, home, beauty, sports, fashion, tools, toys, phones |
| Google Trends | 40 | 8 categorías × 5 términos Colombia |
| **Total** | **456** | — |

## Criterios de aceptación

| Criterio | Estado |
|---|---|
| ≥ 2 fuentes con datos reales | ✅ |
| ≥ 50 ítems | ✅ 456 |
| Build sin errores | ✅ `npm run build` pasa |
| README con instrucciones | ✅ |

## Bloqueos documentados

| Fuente | Error | Decisión |
|---|---|---|
| Mercado Libre API | 403 desde este entorno (IP bloqueada por PolicyAgent) | Reemplazado por Amazon HTML |
| Google Trends API directa | 404 | Resuelto via pytrends |
| Linio Colombia | DNS no resuelve | Descartado |
| Amazon /fashion URL | 0 ítems con URL incorrecta | Corregida a `/zgbs/fashion` |
