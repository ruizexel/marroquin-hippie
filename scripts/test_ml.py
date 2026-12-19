import httpx

# Probar sin category ID, con query directa
for url, params in [
    ("https://api.mercadolibre.com/sites/MCO/search",
     {"q": "audífonos", "limit": 5}),
    ("https://api.mercadolibre.com/sites/MCO/search",
     {"category": "MCO1000", "limit": 5}),
    ("https://api.mercadolibre.com/sites/MCO/trending_searches",
     {}),
]:
    resp = httpx.get(url, params=params, timeout=10,
                     headers={"User-Agent": "Mozilla/5.0"})
    print(f"GET {url[:60]} => {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        items = data.get("results", data.get("content", [data] if isinstance(data, dict) else data))
        print(f"  Items: {len(items)}")
        if items:
            first = items[0]
            print(f"  Primero: {str(first)[:120]}")
        break
