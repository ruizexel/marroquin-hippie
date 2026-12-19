"use client";

import useSWR from "swr";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then(r => r.json());

export default function ProductPage() {
  const { id } = useParams();
  const router = useRouter();
  const { data: p, isLoading } = useSWR(`${API}/products/${id}`, fetcher);
  const [qty, setQty] = useState(1);
  const [added, setAdded] = useState(false);

  const handleAddToCart = () => {
    setAdded(true);
    setTimeout(() => setAdded(false), 2000);
  };

  if (isLoading) {
    return (
      <div style={{
        display: "grid", gridTemplateColumns: "1fr 1fr", gap: 32,
        backgroundColor: "var(--surface)", border: "2px solid var(--border)",
        borderRadius: "var(--r-lg)", padding: 32, animation: "pulse 1.5s infinite"
      }}>
        <div style={{ height: 400, backgroundColor: "var(--surface-strong)", borderRadius: "var(--r-md)" }} />
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {[80, 60, 40, 100, 50].map((w, i) => (
            <div key={i} style={{ height: 20, width: `${w}%`, backgroundColor: "var(--surface-strong)", borderRadius: 4 }} />
          ))}
        </div>
      </div>
    );
  }

  if (!p || p.detail) {
    return (
      <div style={{ textAlign: "center", padding: "5rem", color: "var(--text-muted)" }}>
        <div style={{ fontSize: "4rem", marginBottom: 16 }}>🌻</div>
        <p style={{ fontFamily: "'Playfair Display', serif", fontSize: "1.5rem" }}>Producto no encontrado</p>
        <button onClick={() => router.back()} style={{
          marginTop: 24,
          padding: "10px 24px",
          border: "2px solid var(--border)",
          borderRadius: "var(--r-md)",
          backgroundColor: "var(--surface)",
          cursor: "pointer",
          fontFamily: "'Nunito Sans', sans-serif",
          fontWeight: 600
        }}>← Volver</button>
      </div>
    );
  }

  return (
    <div>
      {/* Breadcrumb */}
      <nav style={{
        fontFamily: "'Nunito Sans', sans-serif",
        fontSize: "0.75rem",
        fontWeight: 600,
        letterSpacing: "0.06em",
        textTransform: "uppercase",
        color: "var(--text-muted)",
        marginBottom: "1.5rem",
        display: "flex", gap: 8, alignItems: "center"
      }}>
        <a href="/" style={{ color: "var(--text-muted)", textDecoration: "none" }}>Inicio</a>
        <span>›</span>
        <a href="/products" style={{ color: "var(--text-muted)", textDecoration: "none" }}>Productos</a>
        <span>›</span>
        <span style={{ color: "var(--primary)" }}>{p.category}</span>
      </nav>

      {/* Card principal */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: 32,
        backgroundColor: "var(--surface)",
        border: "2px solid var(--border)",
        borderRadius: "var(--r-lg)",
        padding: 32,
        boxShadow: "5px 5px 0 var(--border)"
      }}>
        {/* Imagen */}
        <div style={{
          position: "relative",
          height: 400,
          backgroundColor: "var(--surface-strong)",
          borderRadius: "var(--r-md)",
          border: "2px solid var(--border)",
          overflow: "hidden"
        }}>
          {p.image_url ? (
            <Image src={p.image_url} alt={p.title} fill style={{ objectFit: "contain", padding: 16 }} unoptimized />
          ) : (
            <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", fontSize: "5rem" }}>📦</div>
          )}
        </div>

        {/* Info */}
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {/* Badge fuente + categoría */}
          <div style={{ display: "flex", gap: 8 }}>
            <span style={{
              backgroundColor: "var(--accent)",
              color: "var(--on-accent)",
              fontFamily: "'Nunito Sans', sans-serif",
              fontSize: "0.65rem", fontWeight: 600,
              letterSpacing: "0.06em", textTransform: "uppercase",
              padding: "3px 10px",
              borderRadius: "var(--r-sm)",
              border: "1px solid var(--border)"
            }}>{p.source}</span>
            <span style={{
              backgroundColor: "rgba(107,122,63,0.15)",
              color: "var(--olive)",
              fontFamily: "'Nunito Sans', sans-serif",
              fontSize: "0.65rem", fontWeight: 600,
              letterSpacing: "0.06em", textTransform: "uppercase",
              padding: "3px 10px",
              borderRadius: "var(--r-sm)",
              border: "1px solid var(--olive)"
            }}>{p.category}</span>
          </div>

          {/* Título */}
          <h1 style={{
            fontFamily: "'Playfair Display', serif",
            fontSize: "clamp(1.5rem, 3vw, 2rem)",
            fontWeight: 700,
            color: "var(--text)",
            lineHeight: 1.2
          }}>{p.title}</h1>

          {/* Precio */}
          {p.sell_price && (
            <div>
              <p style={{
                fontFamily: "'Nunito Sans', sans-serif",
                fontSize: "0.75rem",
                fontWeight: 600,
                letterSpacing: "0.06em",
                textTransform: "uppercase",
                color: "var(--text-muted)",
                marginBottom: 4
              }}>Precio</p>
              <p style={{
                fontFamily: "'Playfair Display', serif",
                fontSize: "2.5rem",
                fontWeight: 700,
                color: "var(--primary)",
                lineHeight: 1
              }}>${p.sell_price.toLocaleString("es-CO")}</p>
            </div>
          )}

          {/* Margen info */}
          {p.margin_pct && (
            <div style={{
              backgroundColor: "rgba(107,122,63,0.1)",
              border: "1px solid var(--olive)",
              borderRadius: "var(--r-sm)",
              padding: "8px 12px",
              display: "flex", alignItems: "center", gap: 8
            }}>
              <span>✓</span>
              <span style={{
                fontFamily: "'Nunito Sans', sans-serif",
                fontSize: "0.875rem",
                color: "var(--olive)",
                fontWeight: 600
              }}>Margen estimado: {p.margin_pct.toFixed(1)}%</span>
            </div>
          )}

          {/* Descripción */}
          {p.description && (
            <p style={{
              fontFamily: "'Nunito Sans', sans-serif",
              fontSize: "0.875rem",
              color: "var(--text-muted)",
              lineHeight: 1.6
            }}>{p.description}</p>
          )}

          {/* Separador */}
          <div style={{ height: 2, backgroundColor: "var(--surface-strong)" }} />

          {/* Cantidad */}
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{
              fontFamily: "'Nunito Sans', sans-serif",
              fontSize: "0.75rem",
              fontWeight: 600,
              letterSpacing: "0.06em",
              textTransform: "uppercase",
              color: "var(--text-muted)"
            }}>Cantidad</span>
            <div style={{
              display: "flex", alignItems: "center",
              border: "2px solid var(--border)",
              borderRadius: "var(--r-md)",
              overflow: "hidden"
            }}>
              {[
                { label: "−", action: () => setQty(q => Math.max(1, q - 1)) },
                { label: String(qty), action: undefined },
                { label: "+", action: () => setQty(q => q + 1) }
              ].map(({ label, action }, i) => (
                <button key={i} onClick={action}
                  disabled={!action}
                  style={{
                    padding: "8px 16px",
                    backgroundColor: !action ? "var(--surface-strong)" : "var(--surface)",
                    border: i > 0 ? "none" : "none",
                    borderLeft: i > 0 ? "2px solid var(--border)" : "none",
                    cursor: action ? "pointer" : "default",
                    fontFamily: "'Nunito Sans', sans-serif",
                    fontWeight: 700,
                    color: "var(--text)",
                    minWidth: 40,
                    textAlign: "center"
                  }}
                >{label}</button>
              ))}
            </div>
          </div>

          {/* CTA */}
          <button
            onClick={handleAddToCart}
            style={{
              backgroundColor: added ? "var(--olive)" : "var(--primary)",
              color: "var(--on-primary)",
              border: "2px solid var(--border)",
              borderRadius: "var(--r-md)",
              padding: "16px 24px",
              fontFamily: "'Nunito Sans', sans-serif",
              fontWeight: 700,
              fontSize: "0.875rem",
              letterSpacing: "0.06em",
              textTransform: "uppercase",
              cursor: "pointer",
              boxShadow: "3px 3px 0 var(--border)",
              transition: "background-color 0.2s, transform 0.1s, box-shadow 0.1s"
            }}
          >
            {added ? "✓ Agregado al carrito" : "Agregar al carrito"}
          </button>
        </div>
      </div>
    </div>
  );
}
