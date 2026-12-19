"""
Scraper: Amazon Best Sellers por categoría.
Usa httpx + BeautifulSoup (sin JS necesario en las páginas de best sellers).
"""
import re
import asyncio
from typing import AsyncIterator

import httpx
from bs4 import BeautifulSoup

from scraper.models import RawProduct

CATEGORY_URLS = {
    "electronics": "https://www.amazon.com/best-sellers-electronics/zgbs/electronics",
    "fashion":     "https://www.amazon.com/best-sellers-clothing/zgbs/apparel",
    "home":        "https://www.amazon.com/best-sellers-home-kitchen/zgbs/home-garden",
    "beauty":      "https://www.amazon.com/best-sellers-beauty/zgbs/beauty",
    "sports":      "https://www.amazon.com/best-sellers-sports/zgbs/sporting-goods",
    "toys":        "https://www.amazon.com/best-sellers-toys/zgbs/toys-and-games",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _parse_price(text: str) -> float:
    nums = re.findall(r"[\d]+\.?\d*", text.replace(",", ""))
    return float(nums[0]) if nums else 0.0


async def scrape(category: str = "electronics", max_pages: int = 2) -> AsyncIterator[RawProduct]:
    base_url = CATEGORY_URLS.get(category, CATEGORY_URLS["electronics"])

    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=20) as client:
        for page_num in range(1, max_pages + 1):
            url = f"{base_url}?pg={page_num}"
            resp = await client.get(url)

            if resp.status_code != 200:
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("div.zg-grid-general-faceout, div[class*='p13n-sc-uncoverable-faceout']")

            for card in cards:
                try:
                    title_el = card.select_one("div._cDEzb_p13n-sc-css-line-clamp-1_1Fn1y, span.a-size-small")
                    price_el = card.select_one("span.p13n-sc-price, span._cDEzb_p13n-sc-price_3mJ9Z")
                    img_el   = card.select_one("img")
                    link_el  = card.select_one("a.a-link-normal")

                    if not title_el or not price_el or not link_el:
                        continue

                    href = link_el.get("href", "")
                    asin_match = re.search(r"/dp/([A-Z0-9]{10})", href)
                    if not asin_match:
                        continue

                    yield RawProduct(
                        source="amazon",
                        external_id=asin_match.group(1),
                        title=title_el.get_text(strip=True),
                        image_url=img_el["src"] if img_el else None,
                        category=category,
                        supplier_price=_parse_price(price_el.get_text()),
                        shipping_cost=0.0,
                    )
                except Exception:
                    continue

            await asyncio.sleep(1.5)
