-- Dropshipping DB Schema

CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source      TEXT NOT NULL,          -- 'aliexpress' | 'amazon'
    external_id TEXT NOT NULL,
    title       TEXT NOT NULL,
    description TEXT,
    image_url   TEXT,
    category    TEXT,
    supplier_price REAL NOT NULL,       -- precio del proveedor (USD)
    shipping_cost  REAL DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(source, external_id)
);

CREATE TABLE IF NOT EXISTS priced_products (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id      INTEGER NOT NULL REFERENCES products(id),
    sell_price      REAL NOT NULL,      -- precio de venta calculado
    margin_pct      REAL NOT NULL,      -- margen aplicado (%)
    competitor_price REAL,             -- precio referencia del mercado
    is_active       BOOLEAN DEFAULT 1,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    priced_product_id INTEGER NOT NULL REFERENCES priced_products(id),
    customer_email  TEXT NOT NULL,
    customer_name   TEXT NOT NULL,
    shipping_address TEXT NOT NULL,
    quantity        INTEGER DEFAULT 1,
    total_paid      REAL NOT NULL,
    status          TEXT DEFAULT 'pending', -- pending | ordered | shipped | delivered | cancelled
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scrape_runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source      TEXT NOT NULL,
    category    TEXT,
    products_found INTEGER DEFAULT 0,
    status      TEXT DEFAULT 'running', -- running | done | failed
    started_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    finished_at DATETIME
);
