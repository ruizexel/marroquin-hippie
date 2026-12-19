"use client";

import { useState, useCallback } from "react";
import useSWR from "swr";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then(r => r.json());

const CATEGORIES = ["", "electronics", "phones", "home", "beauty", "sports", "fashion", "tools", "toys"];
const SOURCES    = ["", "amazon", "google_trends", "mercadolibre"];
const TYPES      = ["", "product", "service"];

interface Item {
  id: number;
  title: string;
  item_type: string;
  category: string;
  source: string;
  price_cop: number | null;
  demand_score: number | null;
  rating: number | null;
  rating_count: number;
  link: string;
  opp_score: number | null;
  opp_score_detail: Record<string, unknown> | null;
  updated_at: string;
}

function ScoreBadge({ score }: { score: number | null }) {
  if (score == null) return <span style={{ color: "var(--text-muted)", fontSize: "0.8rem" }}>—</span>;
  const color = score >= 60 ? "var(--olive)" : score >= 40 ? "var(--accent)" : "var(--primary)";
  return (
    <span style={{
      display: "inline-block",
      minWidth: 44,
      textAlign: "center",
      fontWeight: 700,
      fontSize: "0.9rem",
      fontFamily: "'Playfair Display', serif",
      color,
      border: `1.5px solid ${color}`,
      borderRadius: "var(--r-sm)",
      padding: "2px 8px",
    }}>
      {score.toFixed(0)}
    </span>
  );
}

function SourceTag({ source }: { source: string }) {
  const colors: Record<string, string> = {
    amazon: "var(--accent)",
    google_trends: "var(--olive)",
    mercadolibre: "var(--primary)",
  };
  return (
    <span style={{
      fontSize: "0.65rem", fontWeight: 700,
      letterSpacing: "0.08em", textTransform: "uppercase",
      padding: "2px 7px",
      borderRadius: "var(--r-sm)",
      border: `1px solid var(--border)`,
      background: colors[source] ?? "var(--surface-strong)",
      color: source === "amazon" ? "var(--on-accent)" : "var(--on-primary)",
    }}>
      {source.replace("_", " ")}
    </span>
  );
}

export default function RankingsPage() {
  const [q,         setQ]         = useState("");
  const [category,  setCategory]  = useState("");
  const [source,    setSource]    = useState("");
  const [itemType,  setItemType]  = useState("");
  const [minPrice,  setMinPrice]  = useState("");
  const [maxPrice,  setMaxPrice]  = useState("");
  const [page,      setPage]      = useState(0);
  const [expanded,  setExpanded]  = useState<number | null>(null);
  const limit = 50;

  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(page * limit),
  });
  if (q)        params.set("q",         q);
  if (category) params.set("category",  category);
  if (source)   params.set("source",    source);
  if (itemType) params.set("item_type", itemType);
  if (minPrice) params.set("min_price", minPrice);
  if (maxPrice) params.set("max_price", maxPrice);

  const { data, isLoading } = useSWR<Item[]>(`${API}/rankings?${params}`, fetcher);

  const csvUrl = `${API}/export/csv?${
    [category && `category=${category}`, source && `source=${source}`]
      .filter(Boolean).join("&")
  }`;

  const reset = useCallback(() => {
    setQ(""); setCategory(""); setSource(""); setItemType("");
    setMinPrice(""); setMaxPrice(""); setPage(0);
  }, []);

  const Select = ({ value, onChange, options, placeholder }: {
    value: string;
    onChange: (v: string) => void;
    options: string[];
    placeholder: string;
  }) => (
    <select
      value={value}
      onChange={e => { onChange(e.target.value); setPage(0); }}
      style={{
        padding: "8px 12px",
        border: "1.5px solid var(--border)",
        borderRadius: "var(--r-md)",
        background: "var(--surface)",
        color: "var(--text)",
        fontSize: "0.875rem",
        fontFamily: "'Nunito Sans', sans-serif",
        cursor: "pointer",
      }}
    >
      <option value="">{placeholder}</option>
      {options.filter(Boolean).map(o => (
        <option key={o} value={o}>{o}</option>
      ))}
    </select>
  );

  return (
    <>
      <div style={{ marginBottom: "1.75rem", display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 12 }}>
        <div>
          <h1 style={{ fontSize: "clamp(1.75rem, 4vw, 2.5rem)", marginBottom: "0.3rem" }}>Ranking de oportunidades</h1>
          <p style={{ color: "var(--text-muted)", fontSize: "0.9375rem" }}>
            Puntaje estimado 0–100 basado en demanda, tendencia, margen y calificación.
          </p>
        </div>
        <a href={csvUrl} download="oportunidades.csv" className="btn btn-secondary" style={{ fontSize: "0.8rem" }}>
          Exportar CSV
        </a>
      </div>

      {/* Filtros */}
      <div style={{
        display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center",
        padding: "16px", background: "var(--surface)",
        border: "1.5px solid var(--border)", borderRadius: "var(--r-lg)",
        marginBottom: "1.5rem", boxShadow: "var(--shadow-card)",
      }}>
        <input
          type="search"
          placeholder="Buscar producto…"
          value={q}
          onChange={e => { setQ(e.target.value); setPage(0); }}
          style={{
            flex: "1 1 200px",
            padding: "8px 12px",
            border: "1.5px solid var(--border)",
            borderRadius: "var(--r-md)",
            background: "var(--surface)",
            color: "var(--text)",
            fontSize: "0.875rem",
            fontFamily: "'Nunito Sans', sans-serif",
          }}
        />
        <Select value={category} onChange={setCategory} options={CATEGORIES} placeholder="Categoría" />
        <Select value={source}   onChange={setSource}   options={SOURCES}    placeholder="Fuente" />
        <Select value={itemType} onChange={setItemType} options={TYPES}      placeholder="Tipo" />
        <input
          type="number" placeholder="Precio min COP"
          value={minPrice}
          onChange={e => { setMinPrice(e.target.value); setPage(0); }}
          style={{
            width: 130, padding: "8px 12px",
            border: "1.5px solid var(--border)", borderRadius: "var(--r-md)",
            background: "var(--surface)", color: "var(--text)",
            fontSize: "0.875rem",
          }}
        />
        <input
          type="number" placeholder="Precio max COP"
          value={maxPrice}
          onChange={e => { setMaxPrice(e.target.value); setPage(0); }}
          style={{
            width: 130, padding: "8px 12px",
            border: "1.5px solid var(--border)", borderRadius: "var(--r-md)",
            background: "var(--surface)", color: "var(--text)",
            fontSize: "0.875rem",
          }}
        />
        <button onClick={reset} className="btn btn-secondary" style={{ fontSize: "0.8rem", padding: "8px 16px" }}>
          Limpiar
        </button>
      </div>

      {/* Tabla */}
      <div style={{
        background: "var(--surface)",
        border: "1.5px solid var(--border)",
        borderRadius: "var(--r-lg)",
        overflow: "hidden",
        boxShadow: "var(--shadow-card)",
        marginBottom: "1.5rem",
      }}>
        {/* Cabecera */}
        <div style={{
          display: "grid",
          gridTemplateColumns: "48px 1fr 110px 100px 90px 90px 80px",
          padding: "10px 16px",
          background: "var(--surface-strong)",
          borderBottom: "1.5px solid var(--border)",
          fontSize: "0.7rem", fontWeight: 700,
          letterSpacing: "0.08em", textTransform: "uppercase",
          color: "var(--text-muted)",
          gap: 8,
        }}>
          <span>#</span>
          <span>Nombre</span>
          <span>Categoría</span>
          <span>Fuente</span>
          <span style={{ textAlign: "right" }}>Precio COP</span>
          <span style={{ textAlign: "right" }}>Demanda</span>
          <span style={{ textAlign: "center" }}>Score</span>
        </div>

        {isLoading ? (
          Array.from({ length: 10 }).map((_, i) => (
            <div key={i} style={{
              display: "grid", gridTemplateColumns: "48px 1fr 110px 100px 90px 90px 80px",
              padding: "12px 16px", gap: 8, borderBottom: "1px solid var(--surface-strong)",
            }}>
              {[20, 60, 15, 12, 10, 10, 8].map((w, j) => (
                <div key={j} className="skeleton" style={{ height: 14, width: `${w * 1.5}px` }} />
              ))}
            </div>
          ))
        ) : (data ?? []).length === 0 ? (
          <div className="empty-state">
            <p>Sin resultados. Ajusta los filtros o ejecuta el scraper.</p>
          </div>
        ) : (
          (data ?? []).map((item, idx) => (
            <div key={item.id}>
              <div
                onClick={() => setExpanded(expanded === item.id ? null : item.id)}
                style={{
                  display: "grid",
                  gridTemplateColumns: "48px 1fr 110px 100px 90px 90px 80px",
                  padding: "12px 16px", gap: 8,
                  borderBottom: "1px solid var(--surface-strong)",
                  cursor: "pointer",
                  background: expanded === item.id ? "rgba(193,68,14,0.04)" : "transparent",
                  transition: "background 0.1s",
                  alignItems: "center",
                }}
              >
                <span style={{ fontSize: "0.75rem", color: "var(--text-muted)", fontWeight: 600 }}>
                  {page * limit + idx + 1}
                </span>
                <span style={{
                  fontSize: "0.875rem", fontWeight: 600, color: "var(--text)",
                  overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap",
                }}>
                  {item.title}
                </span>
                <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>{item.category}</span>
                <SourceTag source={item.source} />
                <span style={{ textAlign: "right", fontSize: "0.875rem", fontWeight: 600, color: "var(--text)" }}>
                  {item.price_cop ? `$${item.price_cop.toLocaleString("es-CO")}` : "—"}
                </span>
                <span style={{ textAlign: "right", fontSize: "0.8rem", color: "var(--text-muted)" }}>
                  {item.demand_score != null ? item.demand_score.toLocaleString("es-CO", { maximumFractionDigits: 0 }) : "—"}
                </span>
                <div style={{ display: "flex", justifyContent: "center" }}>
                  <ScoreBadge score={item.opp_score} />
                </div>
              </div>

              {/* Fila expandida */}
              {expanded === item.id && (
                <div style={{
                  padding: "12px 20px 16px",
                  background: "rgba(193,68,14,0.03)",
                  borderBottom: "1.5px solid var(--border)",
                  display: "flex", gap: 32, flexWrap: "wrap",
                  fontSize: "0.8125rem",
                }}>
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ color: "var(--text-muted)", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase", fontSize: "0.7rem" }}>
                      Desglose del score (estimado)
                    </span>
                    {item.opp_score_detail && typeof item.opp_score_detail === "object" && (
                      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginTop: 4 }}>
                        {["demand_norm", "trend_bonus", "margin_norm", "rating_norm"].map(k => {
                          const detail = item.opp_score_detail as Record<string, number>;
                          const weights: Record<string, number> = { demand_norm: 40, trend_bonus: 20, margin_norm: 25, rating_norm: 15 };
                          return (
                            <div key={k} style={{ textAlign: "center" }}>
                              <div style={{ fontSize: "1rem", fontWeight: 700, color: "var(--primary)", fontFamily: "'Playfair Display', serif" }}>
                                {((detail[k] ?? 0) * weights[k]).toFixed(1)}
                              </div>
                              <div style={{ fontSize: "0.65rem", color: "var(--text-muted)", textTransform: "uppercase", letterSpacing: "0.06em" }}>
                                {k.replace("_norm", "").replace("_", " ")} ×{weights[k]}%
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ color: "var(--text-muted)", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase", fontSize: "0.7rem" }}>Calificación</span>
                    <span>{item.rating != null ? `${item.rating} / 5 (${item.rating_count} reseñas)` : "Sin datos"}</span>
                  </div>
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ color: "var(--text-muted)", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase", fontSize: "0.7rem" }}>Enlace</span>
                    {item.link
                      ? <a href={item.link} target="_blank" rel="noopener noreferrer" style={{ color: "var(--primary)", textDecoration: "underline" }}>Ver fuente</a>
                      : <span>—</span>
                    }
                  </div>
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ color: "var(--text-muted)", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase", fontSize: "0.7rem" }}>Actualizado</span>
                    <span>{item.updated_at?.slice(0, 10)}</span>
                  </div>
                  <HistorySparkline productId={item.id} />
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {/* Paginación */}
      {!isLoading && (data?.length ?? 0) > 0 && (
        <div className="pagination">
          <button className="btn btn-secondary" disabled={page === 0}
            onClick={() => setPage(p => Math.max(0, p - 1))}
            style={{ opacity: page === 0 ? 0.4 : 1, cursor: page === 0 ? "not-allowed" : "pointer" }}>
            Anterior
          </button>
          <span className="pagination__label">p. {page + 1}</span>
          <button className="btn btn-primary" disabled={!data || data.length < limit}
            onClick={() => setPage(p => p + 1)}
            style={{ opacity: !data || data.length < limit ? 0.4 : 1, cursor: !data || data.length < limit ? "not-allowed" : "pointer" }}>
            Siguiente
          </button>
        </div>
      )}
    </>
  );
}

function HistorySparkline({ productId }: { productId: number }) {
  const { data } = useSWR<Array<{ captured_at: string; opp_score: number | null }>>(
    `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/products/${productId}/history?limit=10`,
    fetcher,
  );

  if (!data || data.length < 2) return null;

  const scores = data.map(d => d.opp_score ?? 0).reverse();
  const max = Math.max(...scores, 1);
  const W = 80, H = 28;

  const pts = scores.map((v, i) =>
    `${(i / (scores.length - 1)) * W},${H - (v / max) * H}`
  ).join(" ");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
      <span style={{ color: "var(--text-muted)", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase", fontSize: "0.7rem" }}>
        Historial score
      </span>
      <svg width={W} height={H} style={{ overflow: "visible" }}>
        <polyline points={pts} fill="none" stroke="var(--primary)" strokeWidth="1.5" />
        {scores.map((v, i) => (
          <circle key={i}
            cx={(i / (scores.length - 1)) * W}
            cy={H - (v / max) * H}
            r="2" fill="var(--primary)" />
        ))}
      </svg>
    </div>
  );
}
