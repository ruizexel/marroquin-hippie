"""
FastAPI — backend principal del proyecto dropshipping.
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
import aiosqlite

DB_PATH = Path(__file__).parent.parent / "db" / "dropship.db"
SCHEMA_PATH = Path(__file__).parent.parent / "db" / "schema.sql"


async def get_db():
    conn = await aiosqlite.connect(DB_PATH)
    conn.row_factory = aiosqlite.Row
    try:
        yield conn
    finally:
        await conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializar DB al arrancar
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as conn:
        schema = SCHEMA_PATH.read_text()
        await conn.executescript(schema)
        await conn.commit()
    yield


app = FastAPI(title="Dropship API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Productos ──────────────────────────────────────────────────────────────────

@app.get("/products")
async def list_products(
    category: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = Query(20, le=100),
    offset: int = 0,
):
    filters, params = [], []
    if category:
        filters.append("p.category = ?")
        params.append(category)
    if source:
        filters.append("p.source = ?")
        params.append(source)

    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    params += [limit, offset]

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            f"""
            SELECT p.id, p.title, p.image_url, p.category, p.source,
                   pp.sell_price, pp.margin_pct
            FROM products p
            LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active = 1
            {where}
            ORDER BY p.id DESC
            LIMIT ? OFFSET ?
            """,
            params,
        )
        rows = await cursor.fetchall()
    return [dict(r) for r in rows]


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """
            SELECT p.*, pp.sell_price, pp.margin_pct
            FROM products p
            LEFT JOIN priced_products pp ON pp.product_id = p.id AND pp.is_active = 1
            WHERE p.id = ?
            """,
            (product_id,),
        )
        row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return dict(row)


# ── Pricer on-demand ───────────────────────────────────────────────────────────

from fastapi import Body
from pricer.pricer import PricingConfig, calculate


@app.post("/price/calculate")
async def price_calculate(
    supplier_price: float = Body(...),
    shipping_cost: float = Body(0.0),
    competitor_price: Optional[float] = Body(None),
    margin_pct: float = Body(40.0),
    strategy: str = Body("margin"),
):
    config = PricingConfig(margin_pct=margin_pct, strategy=strategy)  # type: ignore[arg-type]
    result = calculate(supplier_price, shipping_cost, competitor_price, config)
    return result.__dict__


# ── Órdenes ───────────────────────────────────────────────────────────────────

from pydantic import BaseModel


class OrderIn(BaseModel):
    priced_product_id: int
    customer_email: str
    customer_name: str
    shipping_address: str
    quantity: int = 1


@app.post("/orders", status_code=201)
async def create_order(order: OrderIn):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        # Verificar que el producto existe y tiene precio
        cursor = await conn.execute(
            "SELECT sell_price FROM priced_products WHERE id = ? AND is_active = 1",
            (order.priced_product_id,),
        )
        pp = await cursor.fetchone()
        if not pp:
            raise HTTPException(status_code=404, detail="Producto o precio no encontrado")

        total = pp["sell_price"] * order.quantity
        cur = await conn.execute(
            """
            INSERT INTO orders (priced_product_id, customer_email, customer_name,
                                shipping_address, quantity, total_paid)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (order.priced_product_id, order.customer_email, order.customer_name,
             order.shipping_address, order.quantity, total),
        )
        await conn.commit()
        return {"order_id": cur.lastrowid, "total_paid": total}


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        )
        row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Orden no encontrada")
    return dict(row)


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.get("/stats")
async def stats():
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cur = await conn.execute("SELECT COUNT(*) as total FROM products")
        products = (await cur.fetchone())["total"]
        cur = await conn.execute("SELECT COUNT(*) as total FROM priced_products WHERE is_active=1")
        priced = (await cur.fetchone())["total"]
        cur = await conn.execute("SELECT COUNT(*) as total, SUM(total_paid) as revenue FROM orders")
        order_row = await cur.fetchone()
    return {
        "products": products,
        "priced": priced,
        "orders": order_row["total"] or 0,
        "revenue": order_row["revenue"] or 0.0,
    }
