"""
Scraper: Amazon Best Sellers — HTML scraping con httpx + BeautifulSoup.
Fuente: https://www.amazon.com/best-sellers/zgbs/<dept>
Respeta rate limits con pausas entre páginas.
"""
import asyncio
import re
from typing import AsyncIterator

import httpx
from bs4 import BeautifulSoup

CATEGORY_URLS = {
    "electronics": "https://www.amazon.com/best-sellers-electronics/zgbs/electronics",
    "phones":      "https://www.amazon.com/best-sellers-cell-phones/zgbs/wireless",
    "home":        "https://www.amazon.com/best-sellers-home-kitchen/zgbs/home-garden",
    "beauty":      "https://www.amazon.com/best-sellers-beauty/zgbs/beauty",
    "sports":      "https://www.amazon.com/best-sellers-sports/zgbs/sporting-goods",
    "tools":       "https://www.amazon.com/best-sellers-tools-home-improvement/zgbs/hi",
    "toys":        "https://www.amazon.com/best-sellers-toys/zgbs/toys-and-games",
    "fashion":     "https://www.amazon.com/best-sellers-clothing/zgbs/apparel",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}

# Tipo de cambio aproximado USD → COP (actualizar periódicamente o desde API de tasa)
USD_TO_COP = 4_150.0


def _parse_price(text: str) -> float:
    clean = re.sub(r"[A-Z]{2,3}\s*", "", text)
    clean = re.sub(r"[^\d.,]", "", clean).replace(",", "")
    nums = re.findall(r"\d+\.?\d*", clean)
    return float(nums[0]) if nums else 0.0


def _parse_rating(text: str) -> float | None:
    m = re.search(r"(\d+\.?\d*)\s+out of", text)
    return float(m.group(1)) if m else None


def _parse_rating_count(text: str) -> int:
    clean = text.replace(",", "").replace(".", "")
    nums = re.findall(r"\d+", clean)
    return int(nums[0]) if nums else 0


async def scrape_with_meta(category: str = "electronics", max_pages: int = 2) -> AsyncIterator[dict]:
    base_url = CATEGORY_URLS.get(category, CATEGORY_URLS["electronics"])
    seen: set[str] = set()

    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=20) as client:
        for page_num in range(1, max_pages + 1):
            url = f"{base_url}?pg={page_num}"
            try:
                resp = await client.get(url)
                if resp.status_code != 200:
                    print(f"[Amazon] HTTP {resp.status_code} en página {page_num}")
                    break
            except Exception as e:
                print(f"[Amazon] Error: {e}")
                break

            soup  = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("div.zg-grid-general-faceout, div[class*='p13n-sc-uncoverable-faceout']")

            for card in cards:
                try:
                    title_el = (
                        card.select_one("div._cDEzb_p13n-sc-css-line-clamp-3_g3dy1")
                        or card.select_one("div._cDEzb_p13n-sc-css-line-clamp-1_1Fn1y")
                        or card.select_one("[class*='line-clamp']")
                    )
                    price_el = (
                        card.select_one("span.a-size-base.a-color-price")
                        or card.select_one("span._cDEzb_p13n-sc-price_3mJ9Z")
                        or card.select_one("span.p13n-sc-price")
                    )
                    img_el    = card.select_one("img")
                    link_el   = card.select_one("a.a-link-normal")
                    rating_el = card.select_one("span.a-icon-alt")
                    votes_el  = card.select_one("span.a-size-small:not([class*='price'])")

                    if not title_el or not link_el:
                        continue

                    href = link_el.get("href", "")
                    asin = re.search(r"/dp/([A-Z0-9]{10})", href)
                    if not asin:
                        continue
                    asin_id = asin.group(1)
                    if asin_id in seen:
                        continue
                    seen.add(asin_id)

                    price_usd = _parse_price(price_el.get_text()) if price_el else 0.0
                    price_cop = round(price_usd * USD_TO_COP, 0) if price_usd else None

                    rating = _parse_rating(rating_el.get_text()) if rating_el else None
                    r_count = _parse_rating_count(votes_el.get_text()) if votes_el else 0

                    full_link = f"https://www.amazon.com/dp/{asin_id}"

                    yield {
                        "source":         "amazon",
                        "external_id":    asin_id,
                        "title":          title_el.get_text(strip=True),
                        "item_type":      "product",
                        "category":       category,
                        "price_cop":      price_cop,
                        "supplier_price": price_usd,
                        "shipping_cost":  0.0,
                        "demand_score":   None,     # Amazon no expone sold_quantity públicamente
                        "rating":         rating,
                        "rating_count":   r_count,
                        "link":           full_link,
                        "image_url":      img_el["src"] if img_el else None,
                    }
                except Exception:
                    continue

            await asyncio.sleep(1.5)
