"use client";

import useSWR from "swr";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then(r => r.json());

export default function ProductPage() {
  const { id }   = useParams();
  const router   = useRouter();
  const { data: p, isLoading } = useSWR(`${API}/products/${id}`, fetcher);
  const [qty, setQty]     = useState(1);
  const [added, setAdded] = useState(false);

  const handleAddToCart = () => {
    setAdded(true);
    setTimeout(() => setAdded(false), 2000);
  };

  if (isLoading) {
    return (
      <div style={{
        display: "grid", gridTemplateColumns: "1fr 1fr", gap: 32,
        background: "var(--surface)", border: "1.5px solid var(--border)",
        borderRadius: "var(--r-lg)", padding: 32,
      }}>
        <div className="skeleton" style={{ height: 380, borderRadius: "var(--r-md)" }} />
        <div style={{ display:"flex", flexDirection:"column", gap: 14 }}>
          {[70, 50, 35, 90, 45].map((w, i) => (
            <div key={i} className="skeleton" style={{ height: 16, width: `${w}%` }} />
          ))}
        </div>
      </div>
    );
  }

  if (!p || p.detail) {
    return (
      <div style={{ textAlign: "center", padding: "5rem 2rem", color: "var(--text-muted)" }}>
        <p style={{ fontFamily: "'Playfair Display', serif", fontSize: "1.25rem", marginBottom: 20 }}>
          Producto no encontrado.
        </p>
        <button className="btn btn-secondary" onClick={() => router.back()}>
          Volver
        </button>
      </div>
    );
  }

  return (
    <>
      {/* Breadcrumb */}
      <nav style={{
        fontSize: "0.75rem", fontWeight: 600,
        letterSpacing: "0.05em", textTransform: "uppercase",
        color: "var(--text-muted)", marginBottom: "1.5rem",
        display: "flex", gap: 8, alignItems: "center",
      }}>
        <a href="/" className="nav-link">Inicio</a>
        <span aria-hidden>›</span>
        <a href="/products" className="nav-link">Tienda</a>
        <span aria-hidden>›</span>
        <span style={{ color: "var(--text)" }}>{p.category}</span>
      </nav>

      {/* Detalle */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))",
        gap: 32,
        background: "var(--surface)",
        border: "1.5px solid var(--border)",
        borderRadius: "var(--r-lg)",
        padding: 32,
        boxShadow: "var(--shadow-card)",
      }}>
        {/* Imagen */}
        <div style={{
          position: "relative", height: 380,
          background: "var(--surface-strong)",
          borderRadius: "var(--r-md)",
          border: "1.5px solid var(--border)",
          overflow: "hidden",
        }}>
          {p.image_url
            ? <Image src={p.image_url} alt={p.title} fill sizes="500px"
                style={{ objectFit:"contain", padding: 16 }} unoptimized />
            : <div style={{ display:"flex", alignItems:"center", justifyContent:"center",
                            height:"100%", fontSize:"4rem", color:"var(--text-muted)" }}>—</div>
          }
        </div>

        {/* Info */}
        <div style={{ display:"flex", flexDirection:"column", gap: 16 }}>
          {/* Tags */}
          <div style={{ display:"flex", gap: 8 }}>
            <span style={{
              background: "var(--accent)", color: "var(--on-accent)",
              fontSize: "0.65rem", fontWeight: 700,
              letterSpacing: "0.08em", textTransform: "uppercase",
              padding: "2px 8px", borderRadius: "var(--r-sm)",
              border: "1px solid var(--border)",
            }}>{p.source}</span>
            <span style={{
              background: "var(--surface-strong)", color: "var(--text-muted)",
              fontSize: "0.65rem", fontWeight: 700,
              letterSpacing: "0.08em", textTransform: "uppercase",
              padding: "2px 8px", borderRadius: "var(--r-sm)",
              border: "1px solid var(--border)",
            }}>{p.category}</span>
          </div>

          {/* Título */}
          <h1 style={{
            fontSize: "clamp(1.375rem, 2.5vw, 1.875rem)",
            lineHeight: 1.2, color: "var(--text)",
          }}>{p.title}</h1>

          {/* Precio */}
          {p.sell_price && (
            <div>
              <p style={{
                fontSize: "0.7rem", fontWeight: 700,
                letterSpacing: "0.08em", textTransform: "uppercase",
                color: "var(--text-muted)", marginBottom: 4,
              }}>Precio</p>
              <p style={{
                fontFamily: "'Playfair Display', serif",
                fontSize: "2.25rem", fontWeight: 700,
                color: "var(--primary)", lineHeight: 1,
              }}>${p.sell_price.toLocaleString("es-CO")}</p>
            </div>
          )}

          {/* Separador */}
          <div style={{ height: 1, background: "var(--surface-strong)" }} />

          {/* Cantidad */}
          <div style={{ display:"flex", alignItems:"center", gap: 12 }}>
            <span style={{
              fontSize: "0.7rem", fontWeight: 700,
              letterSpacing: "0.08em", textTransform: "uppercase",
              color: "var(--text-muted)",
            }}>Cantidad</span>
            <div style={{
              display: "flex", alignItems: "center",
              border: "1.5px solid var(--border)",
              borderRadius: "var(--r-md)", overflow: "hidden",
            }}>
              <button
                onClick={() => setQty(q => Math.max(1, q - 1))}
                style={{
                  width: 36, height: 36,
                  background: "var(--surface)", border: "none",
                  cursor: "pointer", fontSize: "1rem", color: "var(--text)",
                  borderRight: "1.5px solid var(--border)",
                }}
              >−</button>
              <span style={{
                width: 40, textAlign: "center",
                fontWeight: 700, fontSize: "0.9375rem",
              }}>{qty}</span>
              <button
                onClick={() => setQty(q => q + 1)}
                style={{
                  width: 36, height: 36,
                  background: "var(--surface)", border: "none",
                  cursor: "pointer", fontSize: "1rem", color: "var(--text)",
                  borderLeft: "1.5px solid var(--border)",
                }}
              >+</button>
            </div>
          </div>

          {/* CTA */}
          <button
            onClick={handleAddToCart}
            className="btn btn-primary"
            style={{ marginTop: 4 }}
          >
            {added ? "Agregado" : "Añadir al carrito"}
          </button>
        </div>
      </div>
    </>
  );
}
