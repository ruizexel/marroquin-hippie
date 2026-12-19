"""
Runner principal — orquesta todos los scrapers y calcula opp_score.
Uso: python -m scraper.runner [--sources ml,gt,amazon] [--categories electronics,home] [--pages 2]
"""
import asyncio
import argparse
import json
from pathlib import Path

import aiosqlite

from scraper import opp_score as opp
from scraper.sources import mercadolibre, google_trends, amazon

DB_PATH     = Path(__file__).parent.parent / "db" / "dropship.db"
SCHEMA_PATH = Path(__file__).parent.parent / "db" / "schema.sql"

SOURCES = {
    "ml":            mercadolibre.scrape_with_meta,
    "google_trends": google_trends.scrape_with_meta,
    "amazon":        amazon.scrape_with_meta,
}

DEFAULT_CATEGORIES = ["electronics", "phones", "home", "beauty", "sports"]


async def init_db(conn: aiosqlite.Connection) -> None:
    await conn.executescript(SCHEMA_PATH.read_text())
    await conn.commit()


async def save_item(conn: aiosqlite.Connection, item: dict) -> int | None:
    """Inserta o actualiza un producto, calcula opp_score y guarda snapshot."""
    score, detail = opp.compute(
        source=item["source"],
        supplier_price=item.get("supplier_price", 0.0),
        price_cop=item.get("price_cop"),
        demand_score=item.get("demand_score"),
        trend_slope=item.get("trend_slope"),
        rating=item.get("rating"),
    )

    cur = await conn.execute(
        """
        INSERT INTO products
            (source, external_id, title, item_type, category, price_cop,
             supplier_price, shipping_cost, demand_score, rating, rating_count,
             link, image_url, opp_score, opp_score_detail)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(source, external_id) DO UPDATE SET
            price_cop         = excluded.price_cop,
            supplier_price    = excluded.supplier_price,
            demand_score      = excluded.demand_score,
            rating            = excluded.rating,
            rating_count      = excluded.rating_count,
            opp_score         = excluded.opp_score,
            opp_score_detail  = excluded.opp_score_detail,
            updated_at        = CURRENT_TIMESTAMP
        """,
        (
            item["source"],
            item["external_id"],
            item["title"],
            item.get("item_type", "product"),
            item.get("category", ""),
            item.get("price_cop"),
            item.get("supplier_price", 0.0),
            item.get("shipping_cost", 0.0),
            item.get("demand_score"),
            item.get("rating"),
            item.get("rating_count", 0),
            item.get("link", ""),
            item.get("image_url", ""),
            score,
            json.dumps(detail, ensure_ascii=False),
        ),
    )
    product_id = cur.lastrowid

    # Snapshot para historial
    await conn.execute(
        """INSERT INTO trend_snapshots (product_id, price_cop, demand_score, opp_score)
           VALUES (?,?,?,?)""",
        (product_id, item.get("price_cop"), item.get("demand_score"), score),
    )
    return product_id


async def run(sources: list[str], categories: list[str], pages: int) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as conn:
        await init_db(conn)

        for source_name in sources:
            scrape_fn = SOURCES.get(source_name)
            if not scrape_fn:
                print(f"[runner] Fuente desconocida: {source_name}. Saltando.")
                continue

            for category in categories:
                run_cur = await conn.execute(
                    "INSERT INTO scrape_runs (source, category) VALUES (?,?)",
                    (source_name, category),
                )
                run_id = run_cur.lastrowid
                await conn.commit()

                count = 0
                print(f"[runner] {source_name} / {category} …")
                try:
                    async for item in scrape_fn(category=category, max_pages=pages):
                        await save_item(conn, item)
                        count += 1
                        print(f"  [{count}] {item['title'][:55]:55s}  score={item.get('demand_score', '?')}")
                        if count % 10 == 0:
                            await conn.commit()

                    await conn.commit()
                    await conn.execute(
                        "UPDATE scrape_runs SET status='done', products_found=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
                        (count, run_id),
                    )
                except Exception as e:
                    print(f"[runner] Error en {source_name}/{category}: {e}")
                    await conn.execute(
                        "UPDATE scrape_runs SET status='failed', finished_at=CURRENT_TIMESTAMP WHERE id=?",
                        (run_id,),
                    )
                await conn.commit()
                print(f"[runner] {source_name}/{category}: {count} ítems")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dropshipping opportunity runner")
    parser.add_argument("--sources",    default="ml,google_trends",
                        help="Fuentes separadas por coma: ml,google_trends,amazon")
    parser.add_argument("--categories", default=",".join(DEFAULT_CATEGORIES),
                        help="Categorías separadas por coma")
    parser.add_argument("--pages",      default=2, type=int)
    args = parser.parse_args()

    sources    = [s.strip() for s in args.sources.split(",")]
    categories = [c.strip() for c in args.categories.split(",")]

    asyncio.run(run(sources, categories, args.pages))


if __name__ == "__main__":
    main()
