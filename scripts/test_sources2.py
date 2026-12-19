"""Segunda ronda de fuentes."""
import httpx

TESTS = [
    # Google Trends explore (pytrends usa este endpoint)
    ("GT-explore", "https://trends.google.com/trends/api/explore",
     {"hl": "es", "tz": -300},
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
      "Accept": "application/json"}),
    # Falabella Colombia API pública
    ("Falabella", "https://www.falabella.com.co/rest/model/falabella/rest/browse/BrowseActor/getBrowseData",
     {"categoryId": "cat70020", "page": 1},
     {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}),
    # Amazon Best Sellers RSS (público)
    ("Amazon-RSS", "https://www.amazon.com/gp/rss/bestsellers/electronics",
     {},
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}),
    # Open Food Facts (productos populares)
    ("OpenFoodFacts", "https://world.openfoodfacts.org/cgi/search.pl",
     {"action": "process", "sort_by": "unique_scans_n", "page_size": 5, "json": 1, "countries": "Colombia"},
     {"User-Agent": "dropshipping-research/1.0 (educational)"}),
    # AliExpress affiliate (open endpoint)
    ("AliExpress-open", "https://gw.aliexpress.com/openapi/param2/2/portals.open.affiliate/listHotProducts/12345678",
     {}, {"User-Agent": "Mozilla/5.0"}),
]

for name, url, params, headers in TESTS:
    try:
        r = httpx.get(url, params=params, headers=headers, timeout=8, follow_redirects=True)
        snippet = r.text[:150].replace("\n", " ")
        print(f"[{r.status_code}] {name}: {snippet}")
    except Exception as e:
        print(f"[ERR] {name}: {e}")
