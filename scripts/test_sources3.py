"""Tercera ronda — APIs verdaderamente públicas."""
import httpx

TESTS = [
    # pytrends (wrapper de Google Trends) — test directo
    ("pytrends-direct", "https://trends.google.com/trends/api/realtimetrends",
     {"hl": "es", "tz": -300, "cat": "all", "fi": 0, "fs": 0, "geo": "CO", "ri": 300, "rs": 20, "sort": 0},
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125"}),
    # Open Library (libros más populares — para validar conectividad)
    ("OpenLibrary", "https://openlibrary.org/trending/daily.json",
     {"limit": 3},
     {"User-Agent": "dropshipping-research/1.0"}),
    # ML con token de app pública (sin secret)
    ("ML-public-token",
     "https://api.mercadolibre.com/sites/MCO/search",
     {"q": "audifonos", "limit": 3, "access_token": ""},
     {"User-Agent": "Mozilla/5.0", "x-format-new": "true"}),
    # Amazon best sellers HTML (scraping)
    ("Amazon-BS-HTML",
     "https://www.amazon.com/best-sellers-electronics/zgbs/electronics",
     {},
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
      "Accept-Language": "en-US,en;q=0.9", "Accept": "text/html"}),
]

for name, url, params, headers in TESTS:
    try:
        r = httpx.get(url, params=params, headers=headers, timeout=10, follow_redirects=True)
        ok = r.status_code == 200
        snippet = r.text[:120].replace("\n", " ")
        print(f"[{r.status_code}] {'OK' if ok else 'FAIL'} {name}: {snippet}")
    except Exception as e:
        print(f"[ERR] {name}: {e}")
