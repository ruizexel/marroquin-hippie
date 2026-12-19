"""
Scraper: Google Trends Colombia — vía pytrends (wrapper no oficial).
NOTA: pytrends no es una API oficial de Google. Google puede bloquear
peticiones si se hacen demasiado seguido. Respeta pausas entre llamadas.
Datos devueltos son índices relativos 0–100, no cifras absolutas de ventas.
"""
import asyncio
import time
from typing import AsyncIterator

try:
    from pytrends.request import TrendReq
    PYTRENDS_AVAILABLE = True
except ImportError:
    PYTRENDS_AVAILABLE = False

# Términos de búsqueda agrupados por categoría para Colombia
TRENDING_QUERIES = {
    "electronics":  ["audífonos inalámbricos", "smartwatch", "cámara de seguridad", "cargador rápido", "bocina bluetooth"],
    "phones":       ["iPhone", "Samsung Galaxy", "Xiaomi", "funda celular", "vidrio templado"],
    "home":         ["organizador cocina", "purificador agua", "lampara led", "colchón viscoelástico", "ventilador usb"],
    "fashion":      ["ropa deportiva", "sneakers", "bolso mujer", "vestido casual", "gorra"],
    "beauty":       ["suero vitamina c", "crema hidratante", "rizador cabello", "afeitadora eléctrica", "perfume"],
    "sports":       ["bicicleta", "mancuernas", "tapete yoga", "rodillera", "cuerda saltar"],
    "tools":        ["taladro inalámbrico", "multímetro", "pistola calor", "nivel láser", "cinta métrica"],
    "toys":         ["lego", "control remoto carro", "muñeca", "rompecabezas", "juego mesa"],
}


def _build_trend_items(category: str, timeframe: str = "today 3-m", geo: str = "CO") -> list[dict]:
    """
    Consulta Google Trends para los términos de una categoría.
    Retorna lista de dicts con nombre, trend_score y datos de historial.
    """
    if not PYTRENDS_AVAILABLE:
        raise RuntimeError("pytrends no está instalado. Ejecuta: pip install pytrends")

    queries = TRENDING_QUERIES.get(category, [])
    if not queries:
        return []

    pytrends = TrendReq(hl="es-CO", tz=-300, timeout=(10, 25))
    results = []

    # Google Trends acepta máx 5 términos por llamada
    for i in range(0, len(queries), 5):
        batch = queries[i : i + 5]
        try:
            pytrends.build_payload(batch, cat=0, timeframe=timeframe, geo=geo)
            interest = pytrends.interest_over_time()

            for term in batch:
                if term not in interest.columns:
                    continue
                series = interest[term]
                trend_score = float(series.mean())          # media del período
                last_score  = float(series.iloc[-1]) if len(series) else 0.0
                # Tendencia: pendiente de los últimos 4 puntos
                recent = series.tail(4)
                slope  = float(recent.iloc[-1] - recent.iloc[0]) if len(recent) >= 2 else 0.0

                results.append({
                    "source":        "google_trends",
                    "external_id":   f"gt_{geo}_{term.replace(' ', '_')}",
                    "title":         term,
                    "item_type":     "product",   # tendencia de producto
                    "category":      category,
                    "price_cop":     None,         # no hay precio en Trends
                    "supplier_price": 0.0,
                    "demand_score":  trend_score,  # índice relativo 0–100
                    "last_score":    last_score,
                    "trend_slope":   slope,        # positivo = sube, negativo = baja
                    "rating":        None,
                    "rating_count":  0,
                    "link":          f"https://trends.google.com/trends/explore?q={term}&geo={geo}",
                    "image_url":     None,
                })
            # Pausa para no saturar — Google bloquea si se hacen llamadas muy seguidas
            time.sleep(1.5)

        except Exception as e:
            print(f"[GT] Error en batch {batch}: {e}")
            continue

    return results


async def scrape_with_meta(category: str = "electronics", max_pages: int = 1) -> AsyncIterator[dict]:
    """
    Interfaz async compatible con el runner principal.
    max_pages no aplica a Trends pero se mantiene para consistencia.
    """
    loop = asyncio.get_event_loop()
    try:
        items = await loop.run_in_executor(None, _build_trend_items, category)
        for item in items:
            yield item
    except Exception as e:
        print(f"[GT] Fallo al obtener trends para '{category}': {e}")
