"""
Runner principal del scraper.
Uso: python -m scraper.runner --source aliexpress --category electronics --pages 3
"""
import asyncio
import argparse
import aiosqlite
from pathlib import Path

from scraper.models import RawProduct
from scraper.sources import aliexpress, amazon

DB_PATH = Path(__file__).parent.parent / "db" / "dropship.db"
SCHEMA_PATH = Path(__file__).parent.parent / "db" / "schema.sql"

SOURCES = {
    "aliexpress": aliexpress.scrape,
    "amazon": amazon.scrape,
}


async def init_db(conn: aiosqlite.Connection) -> None:
    schema = SCHEMA_PATH.read_text()
    await conn.executescript(schema)
    await conn.commit()


async def save_product(conn: aiosqlite.Connection, p: RawProduct) -> None:
    await conn.execute(
        """
        INSERT INTO products (source, external_id, title, description, image_url,
                              category, supplier_price, shipping_cost)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(source, external_id) DO UPDATE SET
            supplier_price = excluded.supplier_price,
            updated_at = CURRENT_TIMESTAMP
        """,
        (p.source, p.external_id, p.title, p.description,
         p.image_url, p.category, p.supplier_price, p.shipping_cost),
    )
    await conn.commit()


async def run(source: str, category: str, pages: int) -> None:
    scrape_fn = SOURCES.get(source)
    if not scrape_fn:
        raise ValueError(f"Fuente desconocida: {source}. Opciones: {list(SOURCES)}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as conn:
        await init_db(conn)

        # Registrar run
        cursor = await conn.execute(
            "INSERT INTO scrape_runs (source, category) VALUES (?, ?)",
            (source, category),
        )
        run_id = cursor.lastrowid
        await conn.commit()

        count = 0
        print(f"[scraper] Iniciando {source} / {category} ({pages} páginas)...")

        async for product in scrape_fn(category=category, max_pages=pages):
            await save_product(conn, product)
            count += 1
            print(f"  [{count}] {product.title[:60]} — ${product.supplier_price:.2f}")

        await conn.execute(
            "UPDATE scrape_runs SET status='done', products_found=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
            (count, run_id),
        )
        await conn.commit()
        print(f"[scraper] Listo. {count} productos guardados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dropshipping scraper")
    parser.add_argument("--source",   default="amazon",      choices=list(SOURCES))
    parser.add_argument("--category", default="electronics")
    parser.add_argument("--pages",    default=2, type=int)
    args = parser.parse_args()
    asyncio.run(run(args.source, args.category, args.pages))


if __name__ == "__main__":
    main()
