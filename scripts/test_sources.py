"""Prueba qué fuentes públicas son accesibles desde este entorno."""
import httpx

TESTS = [
    # ML con headers de browser real
    ("ML-browser-headers", "GET", "https://api.mercadolibre.com/sites/MCO/search",
     {"q": "audífonos", "limit": 3},
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
      "Accept": "application/json", "Accept-Language": "es-CO,es;q=0.9",
      "Referer": "https://www.mercadolibre.com.co/"}),
    # ML público sin auth
    ("ML-items", "GET", "https://api.mercadolibre.com/items/MCO1234567",
     {}, {"User-Agent": "Mozilla/5.0"}),
    # Google Trends API
    ("GT-daily", "GET",
     "https://trends.google.com/trends/api/dailytrends",
     {"hl": "es", "tz": -300, "geo": "CO", "ns": 15},
     {"User-Agent": "Mozilla/5.0"}),
    # Linio Colombia
    ("Linio", "GET", "https://www.linio.com.co/api/catalog/product/list",
     {"page": 1, "size": 5}, {"User-Agent": "Mozilla/5.0"}),
]

for name, method, url, params, headers in TESTS:
    try:
        r = httpx.get(url, params=params, headers=headers, timeout=8, follow_redirects=True)
        snippet = r.text[:120].replace("\n", " ")
        print(f"[{r.status_code}] {name}: {snippet}")
    except Exception as e:
        print(f"[ERR] {name}: {e}")
