"""
Scraper: AliExpress Top Sellers por categoría.
Usa Playwright para renderizar JS antes de parsear.
"""
import asyncio
import re
from typing import AsyncIterator

from playwright.async_api import async_playwright, Page
from bs4 import BeautifulSoup

from scraper.models import RawProduct

CATEGORY_URLS = {
    "electronics":  "https://www.aliexpress.com/category/44/consumer-electronics.html?SortType=total_tranpro_desc",
    "fashion":      "https://www.aliexpress.com/category/3/apparel-accessories.html?SortType=total_tranpro_desc",
    "home":         "https://www.aliexpress.com/category/13/home-garden.html?SortType=total_tranpro_desc",
    "beauty":       "https://www.aliexpress.com/category/66/health-beauty.html?SortType=total_tranpro_desc",
    "sports":       "https://www.aliexpress.com/category/18/sports-entertainment.html?SortType=total_tranpro_desc",
}


async def _parse_price(text: str) -> float:
    """Extrae el primer número flotante de un string de precio."""
    nums = re.findall(r"[\d,]+\.?\d*", text.replace(",", ""))
    return float(nums[0]) if nums else 0.0


async def _scrape_page(page: Page, category: str) -> list[RawProduct]:
    products: list[RawProduct] = []

    await page.wait_for_load_state("networkidle", timeout=20_000)
    html = await page.content()
    soup = BeautifulSoup(html, "html.parser")

    # Selector genérico — AliExpress cambia clases con frecuencia
    cards = soup.select("a.manhattan--container--1lP57Ag, div[class*='product-snippet']")

    for card in cards[:30]:
        try:
            title_el = card.select_one("[class*='title'], h3")
            price_el = card.select_one("[class*='price'], [class*='Price']")
            img_el   = card.select_one("img")
            href     = card.get("href", "")

            if not title_el or not price_el:
                continue

            external_id = re.search(r"/(\d+)\.html", href)
            if not external_id:
                continue

            products.append(RawProduct(
                source="aliexpress",
                external_id=external_id.group(1),
                title=title_el.get_text(strip=True),
                image_url=img_el["src"] if img_el else None,
                category=category,
                supplier_price=await _parse_price(price_el.get_text()),
                shipping_cost=0.0,
            ))
        except Exception:
            continue

    return products


async def scrape(category: str = "electronics", max_pages: int = 2) -> AsyncIterator[RawProduct]:
    base_url = CATEGORY_URLS.get(category, CATEGORY_URLS["electronics"])

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        for page_num in range(1, max_pages + 1):
            url = f"{base_url}&page={page_num}"
            await page.goto(url, timeout=30_000)
            products = await _scrape_page(page, category)
            for p in products:
                yield p
            await asyncio.sleep(2)  # respetar rate limit

        await browser.close()
