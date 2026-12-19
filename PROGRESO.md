# PROGRESO

## Estado general
Ciclo 1 — Completado

## Funcionalidades

| # | Funcionalidad | Estado |
|---|---|---|
| 1 | Recolección ≥ 2 fuentes | ✅ Amazon (HTML) + Google Trends (pytrends) |
| 2 | Datos por ítem completos | ✅ nombre, tipo, categoría, precio COP, demanda, calificación, enlace, fuente, fecha |
| 3 | Puntaje oportunidad 0–100 | ✅ Fórmula documentada en `scraper/opp_score.py` |
| 4 | Panel ranking + búsqueda + filtros | ✅ `/rankings` en web |
| 5 | Historial de datos | ✅ `trend_snapshots` + sparkline en detalle |
| 6 | Exportación CSV | ✅ `GET /export/csv` |

## Bloqueos documentados

| Fuente | Error | Decisión |
|---|---|---|
| Mercado Libre API | 403 desde este entorno (IP bloqueada) | Reemplazado por Amazon HTML |
| Google Trends API directa | 404 | Resuelto via pytrends (wrapper) |
| Linio Colombia | DNS no resuelve | Descartado |

## Datos actuales en DB
- Amazon: 189 productos reales (electronics, home, beauty)
- Google Trends: 10 términos de tendencia Colombia
- Total: 199 ítems con opp_score calculado

## Archivos clave

| Archivo | Rol |
|---|---|
| `scraper/sources/amazon.py` | Scraper Amazon HTML |
| `scraper/sources/google_trends.py` | Scraper Google Trends |
| `scraper/opp_score.py` | Fórmula opp_score documentada |
| `scraper/runner.py` | Runner unificado |
| `api/main.py` | FastAPI con /rankings, /export/csv, /history |
| `web/src/app/rankings/page.tsx` | Panel de ranking |
| `db/schema.sql` | Schema v2 con historial |

## Ciclo 2 — Pendiente
- [ ] Correr scraper en más categorías (sports, fashion, tools, toys) para llegar a 50+ ítems por fuente
- [ ] Lint y build sin errores (`npm run build`)
- [ ] README actualizado con instrucciones de ejecución
