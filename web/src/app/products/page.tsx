"use client";

import { useState } from "react";
import useSWR from "swr";
import Image from "next/image";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then(r => r.json());

const CATEGORIES = [
  { slug: "",            label: "Todos",        emoji: "✨" },
  { slug: "electronics", label: "Electrónica",  emoji: "📱" },
  { slug: "fashion",     label: "Moda",         emoji: "👗" },
  { slug: "home",        label: "Hogar",        emoji: "🏠" },
  { slug: "beauty",      label: "Belleza",      emoji: "🌸" },
  { slug: "sports",      label: "Deportes",     emoji: "⚽" },
  { slug: "toys",        label: "Juguetes",     emoji: "🧸" },
];

interface Product {
  id: number;
  title: string;
  image_url: string | null;
  category: string;
  source: string;
  sell_price: number | null;
  supplier_price?: number;
}

function ProductCard({ p }: { p: Product }) {
  return (
    <Link href={`/products/${p.id}`} className="product-card">
      {/* Imagen */}
      <div style={{
        position: "relative",
        height: 200,
        backgroundColor: "var(--surface-strong)",
        borderBottom: "2px solid var(--border)",
      }}>
        {p.image_url ? (
          <Image src={p.image_url} alt={p.title} fill style={{ objectFit: "contain", padding: 8 }} unoptimized />
        ) : (
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", fontSize: "3rem" }}>📦</div>
        )}
        <span style={{
          position: "absolute", top: 8, right: 8,
          backgroundColor: "var(--accent)",
          color: "var(--on-accent)",
          fontFamily: "'Nunito Sans', sans-serif",
          fontSize: "0.65rem", fontWeight: 600,
          letterSpacing: "0.06em", textTransform: "uppercase",
          padding: "2px 8px",
          borderRadius: "var(--r-sm)",
          border: "1px solid var(--border)",
        }}>
          {p.source}
        </span>
      </div>

      {/* Info */}
      <div style={{ padding: 16, flex: 1, display: "flex", flexDirection: "column", gap: 8 }}>
        <p style={{
          fontFamily: "'Nunito Sans', sans-serif",
          fontSize: "0.875rem", fontWeight: 600,
          color: "var(--text)", lineHeight: 1.4,
          display: "-webkit-box",
          WebkitLineClamp: 2,
          WebkitBoxOrient: "vertical",
          overflow: "hidden",
        }}>{p.title}</p>

        <div style={{ marginTop: "auto" }}>
          {p.sell_price ? (
            <span style={{
              fontFamily: "'Playfair Display', serif",
              fontSize: "1.25rem", fontWeight: 700,
              color: "var(--primary)",
            }}>
              ${p.sell_price.toLocaleString("es-CO")}
            </span>
          ) : (
            <span style={{ color: "var(--text-muted)", fontSize: "0.875rem" }}>Sin precio</span>
          )}
        </div>
      </div>
    </Link>
  );
}

function SkeletonCard() {
  return (
    <div style={{
      backgroundColor: "var(--surface)",
      border: "2px solid var(--border)",
      borderRadius: "var(--r-lg)",
      overflow: "hidden"
    }}>
      <div style={{ height: 200, backgroundColor: "var(--surface-strong)", animation: "pulse 1.5s infinite" }} />
      <div style={{ padding: 16, display: "flex", flexDirection: "column", gap: 8 }}>
        <div style={{ height: 16, borderRadius: 4, backgroundColor: "var(--surface-strong)", width: "80%" }} />
        <div style={{ height: 16, borderRadius: 4, backgroundColor: "var(--surface-strong)", width: "60%" }} />
        <div style={{ height: 24, borderRadius: 4, backgroundColor: "var(--surface-strong)", width: "40%", marginTop: 8 }} />
      </div>
    </div>
  );
}

export default function ProductsPage() {
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(0);
  const limit = 20;

  const url = `${API}/products?limit=${limit}&offset=${page * limit}${category ? `&category=${category}` : ""}`;
  const { data, isLoading } = useSWR<Product[]>(url, fetcher);

  return (
    <>
      {/* Header de página */}
      <div style={{ marginBottom: "2rem" }}>
        <h1 style={{
          fontFamily: "'Playfair Display', serif",
          fontSize: "clamp(2rem, 5vw, 3rem)",
          color: "var(--text)",
          marginBottom: "0.5rem"
        }}>Productos</h1>
        <p style={{ color: "var(--text-muted)", fontFamily: "'Nunito Sans', sans-serif" }}>
          Los más vendidos, con precio ajustado para ti.
        </p>
      </div>

      {/* Filtros de categoría */}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: "2rem" }}>
        {CATEGORIES.map(c => (
          <button
            key={c.slug}
            onClick={() => { setCategory(c.slug); setPage(0); }}
            style={{
              display: "flex", alignItems: "center", gap: 6,
              padding: "8px 16px",
              borderRadius: "var(--r-md)",
              border: "2px solid var(--border)",
              backgroundColor: category === c.slug ? "var(--primary)" : "var(--surface)",
              color: category === c.slug ? "var(--on-primary)" : "var(--text)",
              fontFamily: "'Nunito Sans', sans-serif",
              fontSize: "0.875rem",
              fontWeight: 600,
              cursor: "pointer",
              boxShadow: category === c.slug ? "2px 2px 0 var(--border)" : "none",
              transition: "all 0.15s"
            }}
          >
            <span>{c.emoji}</span> {c.label}
          </button>
        ))}
      </div>

      {/* Grid */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
        gap: 16,
        marginBottom: "2.5rem"
      }}>
        {isLoading
          ? Array.from({ length: 8 }).map((_, i) => <SkeletonCard key={i} />)
          : (data ?? []).length === 0
            ? (
              <div style={{
                gridColumn: "1/-1",
                textAlign: "center",
                padding: "4rem",
                color: "var(--text-muted)",
                fontFamily: "'Playfair Display', serif",
                fontSize: "1.25rem"
              }}>
                🌻 Aún no hay productos en esta categoría.<br />
                <span style={{ fontSize: "0.875rem", fontFamily: "'Nunito Sans', sans-serif" }}>
                  Corre el scraper para traerlos.
                </span>
              </div>
            )
            : (data ?? []).map(p => <ProductCard key={p.id} p={p} />)
        }
      </div>

      {/* Paginación */}
      {!isLoading && (data?.length ?? 0) > 0 && (
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 12 }}>
          <button
            onClick={() => setPage(p => Math.max(0, p - 1))}
            disabled={page === 0}
            style={{
              padding: "10px 20px",
              border: "2px solid var(--border)",
              borderRadius: "var(--r-md)",
              backgroundColor: page === 0 ? "var(--surface-strong)" : "var(--surface)",
              color: page === 0 ? "var(--text-muted)" : "var(--text)",
              fontFamily: "'Nunito Sans', sans-serif",
              fontWeight: 600,
              cursor: page === 0 ? "not-allowed" : "pointer",
              boxShadow: "2px 2px 0 var(--border)"
            }}
          >← Anterior</button>

          <span style={{
            fontFamily: "'Nunito Sans', sans-serif",
            fontWeight: 600,
            color: "var(--text-muted)",
            padding: "0 8px"
          }}>
            Página {page + 1}
          </span>

          <button
            onClick={() => setPage(p => p + 1)}
            disabled={!data || data.length < limit}
            style={{
              padding: "10px 20px",
              border: "2px solid var(--border)",
              borderRadius: "var(--r-md)",
              backgroundColor: !data || data.length < limit ? "var(--surface-strong)" : "var(--primary)",
              color: !data || data.length < limit ? "var(--text-muted)" : "var(--on-primary)",
              fontFamily: "'Nunito Sans', sans-serif",
              fontWeight: 600,
              cursor: !data || data.length < limit ? "not-allowed" : "pointer",
              boxShadow: "2px 2px 0 var(--border)"
            }}
          >Siguiente →</button>
        </div>
      )}
    </>
  );
}
