"""
Scraper: Mercado Libre Colombia — API pública oficial.
Docs: https://developers.mercadolibre.com.co/es_ar/items-y-busquedas
No requiere autenticación para búsquedas y listados públicos.
Respeta rate limits: máx 10 req/s según TOS.
"""
import asyncio
from typing import AsyncIterator

import httpx

from scraper.models import RawProduct

BASE_URL  = "https://api.mercadolibre.com"
SITE_ID   = "MCO"   # Colombia
PAGE_SIZE = 50      # máximo permitido por la API

# Categorías MercadoLibre Colombia más relevantes para dropshipping
CATEGORIES = {
    "electronics":  "MCO1000",   # Electrónica, Audio y Video
    "phones":       "MCO1051",   # Celulares y Teléfonos
    "home":         "MCO1574",   # Hogar, Muebles y Jardín
    "fashion":      "MCO1430",   # Ropa y Accesorios
    "beauty":       "MCO1246",   # Salud y Belleza
    "sports":       "MCO1276",   # Deportes y Fitness
    "tools":        "MCO1500",   # Herramientas
    "toys":         "MCO5726",   # Juegos y Juguetes
}


async def _fetch_page(client: httpx.AsyncClient, category_id: str, offset: int) -> dict:
    resp = await client.get(
        f"{BASE_URL}/sites/{SITE_ID}/search",
        params={
            "category": category_id,
            "sort":     "sold_quantity_desc",   # orden por más vendidos
            "limit":    PAGE_SIZE,
            "offset":   offset,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


async def scrape(category: str = "electronics", max_pages: int = 2) -> AsyncIterator[RawProduct]:
    category_id = CATEGORIES.get(category)
    if not category_id:
        raise ValueError(f"Categoría desconocida: {category}. Opciones: {list(CATEGORIES)}")

    async with httpx.AsyncClient(
        headers={"User-Agent": "dropshipping-research/1.0"},
        follow_redirects=True,
    ) as client:
        for page in range(max_pages):
            offset = page * PAGE_SIZE
            try:
                data = await _fetch_page(client, category_id, offset)
            except httpx.HTTPStatusError as e:
                print(f"[ML] HTTP {e.response.status_code} en página {page+1}: {e}")
                break
            except Exception as e:
                print(f"[ML] Error en página {page+1}: {e}")
                break

            results = data.get("results", [])
            if not results:
                break

            for item in results:
                try:
                    price_cop = float(item.get("price") or 0)
                    # sold_quantity es el indicador de demanda real de ML
                    sold = item.get("sold_quantity") or 0
                    # installments puede tener precio total cuando hay cuotas
                    link  = item.get("permalink", "")
                    title = item.get("title", "").strip()
                    if not title:
                        continue

                    # Calificación: ML no la devuelve en search, viene de reviews
                    # Lo marcamos como None (dato no disponible en este endpoint)
                    reviews = item.get("reviews", {})
                    rating  = reviews.get("rating_average") if reviews else None

                    yield RawProduct(
                        source="mercadolibre",
                        external_id=str(item["id"]),
                        title=title,
                        image_url=(item.get("thumbnail") or "").replace("http://", "https://"),
                        category=category,
                        supplier_price=price_cop,
                        shipping_cost=0.0,
                        # Campos extra vía atributos del modelo base
                        # (guardados en el runner directamente)
                        description=None,
                    )
                except Exception:
                    continue

            # ML recomienda no superar 10 req/s
            await asyncio.sleep(0.2)


async def scrape_with_meta(category: str = "electronics", max_pages: int = 2):
    """
    Versión que devuelve el item completo (con link, sold_quantity, rating).
    Usada por el runner de oportunidad.
    """
    category_id = CATEGORIES.get(category)
    if not category_id:
        return

    async with httpx.AsyncClient(
        headers={"User-Agent": "dropshipping-research/1.0"},
        follow_redirects=True,
    ) as client:
        for page in range(max_pages):
            offset = page * PAGE_SIZE
            try:
                data = await _fetch_page(client, category_id, offset)
            except Exception as e:
                print(f"[ML] Error: {e}")
                break

            for item in data.get("results", []):
                try:
                    yield {
                        "source":       "mercadolibre",
                        "external_id":  str(item["id"]),
                        "title":        item.get("title", "").strip(),
                        "item_type":    "product",
                        "category":     category,
                        "price_cop":    float(item.get("price") or 0),
                        "supplier_price": float(item.get("price") or 0),
                        "demand_score": float(item.get("sold_quantity") or 0),
                        "rating":       None,  # no disponible en /search
                        "rating_count": int(item.get("reviews", {}).get("total", 0)) if item.get("reviews") else 0,
                        "link":         item.get("permalink", ""),
                        "image_url":    (item.get("thumbnail") or "").replace("http://", "https://"),
                    }
                except Exception:
                    continue
            await asyncio.sleep(0.2)
