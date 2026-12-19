-- Dropshipping DB Schema v2
-- Campos marcados (estimado) se calculan, no son datos directos de la fuente.

CREATE TABLE IF NOT EXISTS products (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source          TEXT    NOT NULL,           -- 'amazon' | 'mercadolibre' | 'google_trends'
    external_id     TEXT    NOT NULL,
    title           TEXT    NOT NULL,
    item_type       TEXT    NOT NULL DEFAULT 'product', -- 'product' | 'service'
    description     TEXT,
    image_url       TEXT,
    category        TEXT,
    price_cop       REAL,                        -- precio en COP (NULL si no aplica)
    supplier_price  REAL    NOT NULL DEFAULT 0,
    shipping_cost   REAL    NOT NULL DEFAULT 0,
    demand_score    REAL,                        -- indicador de ventas/demanda (fuente directa)
    rating          REAL,                        -- calificación 0-5
    rating_count    INTEGER,
    link            TEXT,                        -- URL del producto en la fuente
    opp_score       REAL,                        -- (estimado) 0-100 puntaje de oportunidad
    opp_score_detail TEXT,                       -- JSON con breakdown del puntaje
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(source, external_id)
);

CREATE TABLE IF NOT EXISTS priced_products (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id       INTEGER NOT NULL REFERENCES products(id),
    sell_price       REAL    NOT NULL,
    margin_pct       REAL    NOT NULL,
    competitor_price REAL,
    is_active        BOOLEAN DEFAULT 1,
    created_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at       DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Historial de snapshots para ver tendencia
CREATE TABLE IF NOT EXISTS trend_snapshots (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id   INTEGER NOT NULL REFERENCES products(id),
    price_cop    REAL,
    demand_score REAL,
    opp_score    REAL,
    captured_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    priced_product_id INTEGER NOT NULL REFERENCES priced_products(id),
    customer_email    TEXT    NOT NULL,
    customer_name     TEXT    NOT NULL,
    shipping_address  TEXT    NOT NULL,
    quantity          INTEGER DEFAULT 1,
    total_paid        REAL    NOT NULL,
    status            TEXT    DEFAULT 'pending',
    created_at        DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scrape_runs (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    source         TEXT    NOT NULL,
    category       TEXT,
    products_found INTEGER DEFAULT 0,
    status         TEXT    DEFAULT 'running',
    started_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    finished_at    DATETIME
);

-- Índices para búsqueda y filtros
CREATE INDEX IF NOT EXISTS idx_products_source    ON products(source);
CREATE INDEX IF NOT EXISTS idx_products_category  ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_opp_score ON products(opp_score DESC);
CREATE INDEX IF NOT EXISTS idx_trend_product      ON trend_snapshots(product_id, captured_at);
