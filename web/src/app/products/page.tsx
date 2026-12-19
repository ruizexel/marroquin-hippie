"use client";

import { useState } from "react";
import useSWR from "swr";
import Image from "next/image";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then(r => r.json());

const CATEGORIES = [
  { slug: "",            label: "Todo" },
  { slug: "electronics", label: "Electrónica" },
  { slug: "fashion",     label: "Moda" },
  { slug: "home",        label: "Hogar" },
  { slug: "beauty",      label: "Belleza" },
  { slug: "sports",      label: "Deportes" },
  { slug: "toys",        label: "Juguetes" },
];

interface Product {
  id: number;
  title: string;
  image_url: string | null;
  category: string;
  source: string;
  sell_price: number | null;
}

function ProductCard({ p }: { p: Product }) {
  return (
    <Link href={`/products/${p.id}`} className="product-card">
      <div className="product-card__img">
        {p.image_url
          ? <Image src={p.image_url} alt={p.title} fill sizes="240px"
              style={{ objectFit: "contain", padding: 8 }} unoptimized />
          : <div style={{ display:"flex", alignItems:"center", justifyContent:"center",
                          height:"100%", fontSize:"2.5rem", color:"var(--text-muted)" }}>—</div>
        }
        <span className="product-card__source">{p.source}</span>
      </div>
      <div className="product-card__body">
        <p className="product-card__title">{p.title}</p>
        {p.sell_price
          ? <p className="product-card__price">${p.sell_price.toLocaleString("es-CO")}</p>
          : <p className="product-card__no-price">Próximamente</p>
        }
      </div>
    </Link>
  );
}

function SkeletonCard() {
  return (
    <div style={{
      background: "var(--surface)", border: "1.5px solid var(--border)",
      borderRadius: "var(--r-lg)", overflow: "hidden",
    }}>
      <div className="skeleton" style={{ height: 190 }} />
      <div style={{ padding: 14, display:"flex", flexDirection:"column", gap: 8 }}>
        <div className="skeleton" style={{ height: 14, width: "78%" }} />
        <div className="skeleton" style={{ height: 14, width: "55%" }} />
        <div className="skeleton" style={{ height: 20, width: "38%", marginTop: 4 }} />
      </div>
    </div>
  );
}

export default function ProductsPage() {
  const [category, setCategory] = useState("");
  const [page, setPage]         = useState(0);
  const limit = 20;

  const url = `${API}/products?limit=${limit}&offset=${page * limit}${category ? `&category=${category}` : ""}`;
  const { data, isLoading } = useSWR<Product[]>(url, fetcher);

  const hasNext = !!(data && data.length === limit);

  return (
    <>
      <div style={{ marginBottom: "1.75rem" }}>
        <h1 style={{ fontSize: "clamp(1.75rem, 4vw, 2.5rem)", marginBottom: "0.4rem" }}>
          Tienda
        </h1>
        <p style={{ color: "var(--text-muted)", fontSize: "0.9375rem" }}>
          {isLoading ? "Cargando productos…" : `${data?.length ?? 0} artículos`}
        </p>
      </div>

      {/* Filtros */}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: "1.75rem" }}>
        {CATEGORIES.map(c => (
          <button
            key={c.slug}
            aria-pressed={category === c.slug}
            className="cat-pill"
            onClick={() => { setCategory(c.slug); setPage(0); }}
          >
            {c.label}
          </button>
        ))}
      </div>

      {/* Grid */}
      <div className="product-grid">
        {isLoading
          ? Array.from({ length: 8 }).map((_, i) => <SkeletonCard key={i} />)
          : (data ?? []).length === 0
            ? (
              <div className="empty-state">
                <p>No hay productos en esta categoría todavía.</p>
                <p style={{ marginTop: 6, fontSize: "0.8125rem" }}>
                  El catálogo se actualiza automáticamente al arrancar el servidor.
                </p>
              </div>
            )
            : (data ?? []).map(p => <ProductCard key={p.id} p={p} />)
        }
      </div>

      {/* Paginación */}
      {!isLoading && (data?.length ?? 0) > 0 && (
        <div className="pagination">
          <button
            className="btn btn-secondary"
            disabled={page === 0}
            onClick={() => setPage(p => Math.max(0, p - 1))}
            style={{ opacity: page === 0 ? 0.4 : 1, cursor: page === 0 ? "not-allowed" : "pointer" }}
          >
            Anterior
          </button>
          <span className="pagination__label">p. {page + 1}</span>
          <button
            className="btn btn-primary"
            disabled={!hasNext}
            onClick={() => setPage(p => p + 1)}
            style={{ opacity: !hasNext ? 0.4 : 1, cursor: !hasNext ? "not-allowed" : "pointer" }}
          >
            Siguiente
          </button>
        </div>
      )}
    </>
  );
}
