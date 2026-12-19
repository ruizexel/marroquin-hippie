import asyncio
import csv
import io
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import aiosqlite
from fastapi import FastAPI, HTTPException, Query
from fastapi import Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from pricer.pricer import PricingConfig, calculate

DB_PATH     = Path(__file__).parent.parent / "db" / "dropship.db"
SCHEMA_PATH = Path(__file__).parent.parent / "db" / "schema.sql"

SCRAPE_SOURCES    = ["ml", "google_trends"]
SCRAPE_CATEGORIES = ["electronics", "phones", "home", "beauty", "sports"]
SCRAPE_PAGES      = 2


async def _init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.executescript(SCHEMA_PATH.read_text())
        await conn.commit()


async def _run_scraper() -> None:
    try:
        from scraper.runner import run as scraper_run
        await scraper_run(SCRAPE_SOURCES, SCRAPE_CATEGORIES, SCRAPE_PAGES)
    except Exception as e:
        print(f"[API] Scraper error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _init_db()
    asyncio.create_task(_run_scraper())
    yield


app = FastAPI(title="Dropship Opportunity API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── helpers ───────────────────────────────────────────────────────────────────

def _row_to_dict(row: aiosqlite.Row) -> dict:
    d = dict(row)
    if d.get("opp_score_detail"):
        try:
            d["opp_score_detail"] = json.loads(d["opp_score_detail"])
        except Exception:
            pass
    return d


# ── Ranking / búsqueda ────────────────────────────────────────────────────────

@app.get("/rankings")
async def rankings(
    q:        Optional[str] = None,
    category: Optional[str] = None,
    source:   Optional[str] = None,
    item_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit:    int = Query(50, le=200),
    offset:   int = 0,
):
    filters, params = [], []

    if q:
        filters.append("p.title LIKE ?")
        params.append(f"%{q}%")
    if category:
        filters.append("p.category = ?"); params.append(category)
    if source:
        filters.append("p.source = ?");   params.append(source)
    if item_type:
        filters.append("p.item_type = ?"); params.append(item_type)
    if min_price is not None:
        filters.append("p.price_cop >= ?"); params.append(min_price)
    if max_price is not None:
        filters.append("p.price_cop <= ?"); params.append(max_price)

    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    params += [limit, offset]

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        rows = await (await conn.execute(
            f"""
            SELECT p.id, p.title, p.item_type, p.category, p.source,
                   p.price_cop, p.demand_score, p.rating, p.rating_count,
                   p.link, p.image_url, p.opp_score, p.opp_score_detail,
                   p.created_at, p.updated_at
            FROM products p
            {where}
            ORDER BY p.opp_score DESC NULLS LAST
            LIMIT ? OFFSET ?
            """,
            params,
        )).fetchall()
    return [_row_to_dict(r) for r in rows]


# ── Detalle de producto ───────────────────────────────────────────────────────

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        row = await (await conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        )).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return _row_to_dict(row)


# ── Historial ─────────────────────────────────────────────────────────────────

@app.get("/products/{product_id}/history")
async def product_history(product_id: int, limit: int = Query(30, le=100)):
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        rows = await (await conn.execute(
            """SELECT captured_at, price_cop, demand_score, opp_score
               FROM trend_snapshots
               WHERE product_id = ?
               ORDER BY captured_at DESC
               LIMIT ?""",
            (product_id, limit),
        )).fetchall()
    return [dict(r) for r in rows]


# ── Exportación CSV ───────────────────────────────────────────────────────────

@app.get("/export/csv")
async def export_csv(
    category:  Optional[str] = None,
    source:    Optional[str] = None,
    min_score: Optional[float] = None,
):
    filters, params = [], []
    if category:   filters.append("category = ?");   params.append(category)
    if source:     filters.append("source = ?");     params.append(source)
    if min_score:  filters.append("opp_score >= ?"); params.append(min_score)
    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        rows = await (await conn.execute(
            f"""SELECT title, item_type, category, source, price_cop,
                       demand_score, rating, rating_count, opp_score, link, updated_at
                FROM products {where}
                ORDER BY opp_score DESC NULLS LAST
                LIMIT 1000""",
            params,
        )).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Nombre", "Tipo", "Categoría", "Fuente", "Precio COP",
        "Demanda", "Calificación", "N° Reseñas", "Opp Score (estimado)",
        "Enlace", "Actualizado"
    ])
    for r in rows:
        writer.writerow([
            r["title"], r["item_type"], r["category"], r["source"],
            r["price_cop"] or "", r["demand_score"] or "",
            r["rating"] or "", r["rating_count"] or "",
            r["opp_score"] or "", r["link"] or "", r["updated_at"],
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=oportunidades.csv"},
    )


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.get("/stats")
async def stats():
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        total     = (await (await conn.execute("SELECT COUNT(*) c FROM products")).fetchone())["c"]
        by_source = await (await conn.execute(
            "SELECT source, COUNT(*) n, AVG(opp_score) avg_score FROM products GROUP BY source"
        )).fetchall()
        top5 = await (await conn.execute(
            "SELECT title, source, opp_score FROM products ORDER BY opp_score DESC LIMIT 5"
        )).fetchall()
    return {
        "total_products": total,
        "by_source": [dict(r) for r in by_source],
        "top5": [dict(r) for r in top5],
    }


# ── Scrape manual ─────────────────────────────────────────────────────────────

@app.post("/scrape")
async def trigger_scrape(
    sources:    list[str] = Body(default=["ml", "google_trends"]),
    categories: list[str] = Body(default=["electronics"]),
    pages:      int       = Body(default=1),
):
    """Lanza un scrape manual en background."""
    from scraper.runner import run as scraper_run
    asyncio.create_task(scraper_run(sources, categories, pages))
    return {"status": "started", "sources": sources, "categories": categories}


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
