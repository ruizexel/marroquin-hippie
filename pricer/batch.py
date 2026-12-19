"""
Aplica el pricer a todos los productos sin precio en la DB.
Uso: python -m pricer.batch --margin 40 --strategy margin
"""
import asyncio
import argparse
from pathlib import Path

import aiosqlite

from pricer.pricer import PricingConfig, calculate, Strategy

DB_PATH = Path(__file__).parent.parent / "db" / "dropship.db"


async def run(config: PricingConfig) -> None:
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row

        # Productos sin precio activo
        cursor = await conn.execute(
            """
            SELECT p.id, p.title, p.supplier_price, p.shipping_cost
            FROM products p
            LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active = 1
            WHERE pp.id IS NULL
            """
        )
        rows = await cursor.fetchall()
        print(f"[pricer] {len(rows)} productos sin precio...")

        for row in rows:
            result = calculate(
                supplier_price=row["supplier_price"],
                shipping_cost=row["shipping_cost"],
                config=config,
            )
            await conn.execute(
                """
                INSERT INTO priced_products (product_id, sell_price, margin_pct, competitor_price)
                VALUES (?, ?, ?, ?)
                """,
                (row["id"], result.sell_price, result.margin_pct, result.competitor_price),
            )
            print(f"  {row['title'][:50]:50s}  costo=${row['supplier_price']:.2f}  venta=${result.sell_price:.2f}  margen={result.margin_pct:.1f}%")

        await conn.commit()
        print(f"[pricer] Listo. {len(rows)} precios calculados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pricer en batch")
    parser.add_argument("--margin",   default=40.0, type=float)
    parser.add_argument("--min-margin", default=15.0, type=float)
    parser.add_argument("--strategy", default="margin", choices=["margin", "competitive", "psychological"])
    parser.add_argument("--fee",      default=0.0, type=float, help="Comisión plataforma %")
    parser.add_argument("--tax",      default=0.0, type=float, help="IVA %")
    args = parser.parse_args()

    config = PricingConfig(
        strategy=args.strategy,
        margin_pct=args.margin,
        min_margin_pct=args.min_margin,
        platform_fee_pct=args.fee,
        tax_rate=args.tax,
    )
    asyncio.run(run(config))


if __name__ == "__main__":
    main()
