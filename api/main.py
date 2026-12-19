from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
import asyncio
import aiosqlite

from pydantic import BaseModel
from pricer.pricer import PricingConfig, calculate

DB_PATH    = Path(__file__).parent.parent / "db" / "dropship.db"
SCHEMA_PATH = Path(__file__).parent.parent / "db" / "schema.sql"

SCRAPE_SOURCES   = ["amazon"]
SCRAPE_CATEGORIES = ["electronics", "home", "beauty", "sports"]
SCRAPE_PAGES     = 2


async def _init_db(conn: aiosqlite.Connection) -> None:
    await conn.executescript(SCHEMA_PATH.read_text())
    await conn.commit()


async def _save_product(conn: aiosqlite.Connection, p) -> None:
    await conn.execute(
        """
        INSERT INTO products (source, external_id, title, description, image_url,
                              category, supplier_price, shipping_cost)
        VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT(source, external_id) DO UPDATE SET
            supplier_price = excluded.supplier_price,
            updated_at = CURRENT_TIMESTAMP
        """,
        (p.source, p.external_id, p.title, p.description,
         p.image_url, p.category, p.supplier_price, p.shipping_cost),
    )


async def _run_scraper() -> None:
    from scraper.sources import amazon
    sources = {"amazon": amazon.scrape}

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        for source_name in SCRAPE_SOURCES:
            scrape_fn = sources[source_name]
            for category in SCRAPE_CATEGORIES:
                cur = await conn.execute(
                    "INSERT INTO scrape_runs (source, category) VALUES (?,?)",
                    (source_name, category),
                )
                run_id = cur.lastrowid
                await conn.commit()
                count = 0
                try:
                    async for product in scrape_fn(category=category, max_pages=SCRAPE_PAGES):
                        await _save_product(conn, product)
                        count += 1
                    await conn.commit()

                    # Calcular precios para los nuevos productos
                    cfg = PricingConfig(margin_pct=40.0)
                    rows = await (await conn.execute(
                        """SELECT p.id, p.supplier_price, p.shipping_cost
                           FROM products p
                           LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active=1
                           WHERE pp.id IS NULL"""
                    )).fetchall()
                    for row in rows:
                        result = calculate(row["supplier_price"], row["shipping_cost"], config=cfg)
                        await conn.execute(
                            "INSERT INTO priced_products (product_id, sell_price, margin_pct) VALUES (?,?,?)",
                            (row["id"], result.sell_price, result.margin_pct),
                        )
                    await conn.commit()

                    await conn.execute(
                        "UPDATE scrape_runs SET status='done', products_found=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
                        (count, run_id),
                    )
                except Exception as e:
                    await conn.execute(
                        "UPDATE scrape_runs SET status='failed', finished_at=CURRENT_TIMESTAMP WHERE id=?",
                        (run_id,),
                    )
                await conn.commit()
                await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as conn:
        await _init_db(conn)

    # Lanzar scraper en background, sin bloquear el arranque
    asyncio.create_task(_run_scraper())
    yield


app = FastAPI(title="Dropship API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Productos ─────────────────────────────────────────────────────────────────

@app.get("/products")
async def list_products(
    category: Optional[str] = None,
    source:   Optional[str] = None,
    limit:    int = Query(20, le=100),
    offset:   int = 0,
):
    filters, params = [], []
    if category:
        filters.append("p.category = ?"); params.append(category)
    if source:
        filters.append("p.source = ?");   params.append(source)
    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    params += [limit, offset]

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        rows = await (await conn.execute(
            f"""SELECT p.id, p.title, p.image_url, p.category, p.source,
                       pp.sell_price, pp.margin_pct
                FROM products p
                LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active=1
                {where}
                ORDER BY p.id DESC LIMIT ? OFFSET ?""",
            params,
        )).fetchall()
    return [dict(r) for r in rows]


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        row = await (await conn.execute(
            """SELECT p.*, pp.sell_price, pp.margin_pct
               FROM products p
               LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active=1
               WHERE p.id = ?""",
            (product_id,),
        )).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return dict(row)


# ── Pricer ────────────────────────────────────────────────────────────────────

@app.post("/price/calculate")
async def price_calculate(
    supplier_price:   float           = Body(...),
    shipping_cost:    float           = Body(0.0),
    competitor_price: Optional[float] = Body(None),
    margin_pct:       float           = Body(40.0),
    strategy:         str             = Body("margin"),
):
    cfg = PricingConfig(margin_pct=margin_pct, strategy=strategy)   # type: ignore[arg-type]
    return calculate(supplier_price, shipping_cost, competitor_price, cfg).__dict__


# ── Órdenes ───────────────────────────────────────────────────────────────────

class OrderIn(BaseModel):
    priced_product_id: int
    customer_email:    str
    customer_name:     str
    shipping_address:  str
    quantity:          int = 1


@app.post("/orders", status_code=201)
async def create_order(order: OrderIn):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        pp = await (await conn.execute(
            "SELECT sell_price FROM priced_products WHERE id=? AND is_active=1",
            (order.priced_product_id,),
        )).fetchone()
        if not pp:
            raise HTTPException(status_code=404, detail="Not found")
        total = pp["sell_price"] * order.quantity
        cur = await conn.execute(
            """INSERT INTO orders (priced_product_id, customer_email, customer_name,
                                   shipping_address, quantity, total_paid)
               VALUES (?,?,?,?,?,?)""",
            (order.priced_product_id, order.customer_email, order.customer_name,
             order.shipping_address, order.quantity, total),
        )
        await conn.commit()
    return {"order_id": cur.lastrowid, "total_paid": total}


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        row = await (await conn.execute(
            "SELECT * FROM orders WHERE id=?", (order_id,)
        )).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return dict(row)


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.get("/stats")
async def stats():
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        products  = (await (await conn.execute("SELECT COUNT(*) c FROM products")).fetchone())["c"]
        priced    = (await (await conn.execute("SELECT COUNT(*) c FROM priced_products WHERE is_active=1")).fetchone())["c"]
        order_row = await (await conn.execute("SELECT COUNT(*) c, SUM(total_paid) rev FROM orders")).fetchone()
    return {
        "products": products,
        "priced":   priced,
        "orders":   order_row["c"] or 0,
        "revenue":  order_row["rev"] or 0.0,
    }
