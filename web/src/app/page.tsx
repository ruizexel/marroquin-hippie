import Link from "next/link";

const CATEGORIES = [
  { slug: "electronics", label: "Electrónica", emoji: "📱" },
  { slug: "fashion",     label: "Moda",        emoji: "👗" },
  { slug: "home",        label: "Hogar",       emoji: "🏠" },
  { slug: "beauty",      label: "Belleza",     emoji: "🌸" },
  { slug: "sports",      label: "Deportes",    emoji: "⚽" },
  { slug: "toys",        label: "Juguetes",    emoji: "🧸" },
];

const FEATURES = [
  { icon: "🔍", title: "Top vendidos",  desc: "Escaneamos miles de productos cada día." },
  { icon: "💰", title: "Precio justo",  desc: "Margen transparente, sin sorpresas." },
  { icon: "🚀", title: "Envío rápido",  desc: "Directo al proveedor, a tu puerta." },
];

export default function Home() {
  return (
    <>
      {/* Hero */}
      <section style={{
        position: "relative",
        overflow: "hidden",
        backgroundColor: "var(--surface)",
        border: "2px solid var(--border)",
        borderRadius: "var(--r-lg)",
        padding: "5rem 2rem",
        textAlign: "center",
        marginBottom: "4rem",
        backgroundImage: `radial-gradient(circle at 10% 20%, rgba(193,68,14,0.08) 0%, transparent 50%),
                          radial-gradient(circle at 90% 80%, rgba(212,160,23,0.10) 0%, transparent 50%)`,
      }}>
        <span style={{
          display: "inline-block",
          fontFamily: "'Nunito Sans', sans-serif",
          fontSize: "0.75rem",
          fontWeight: 600,
          letterSpacing: "0.1em",
          textTransform: "uppercase",
          color: "var(--primary)",
          backgroundColor: "rgba(193,68,14,0.1)",
          border: "1px solid rgba(193,68,14,0.3)",
          borderRadius: "var(--r-sm)",
          padding: "4px 12px",
          marginBottom: "1.5rem",
        }}>
          🌻 Dropshipping · Alpha
        </span>

        <h1 style={{
          fontSize: "clamp(2.5rem, 6vw, 4rem)",
          color: "var(--text)",
          marginBottom: "1.5rem",
        }}>
          Los mejores productos,<br />
          <span style={{ color: "var(--primary)" }}>al mejor precio</span>
        </h1>

        <p style={{
          fontFamily: "'Nunito Sans', sans-serif",
          fontSize: "1.125rem",
          color: "var(--text-muted)",
          maxWidth: 480,
          margin: "0 auto 2.5rem",
        }}>
          Buscamos los más vendidos del mundo y los ajustamos para ti.
        </p>

        <Link href="/products" className="btn-primary">
          Ver productos →
        </Link>
      </section>

      {/* Features */}
      <section style={{ marginBottom: "4rem" }}>
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: 16,
        }}>
          {FEATURES.map(f => (
            <div key={f.title} className="feature-card">
              <div style={{ fontSize: "2rem", marginBottom: 8 }}>{f.icon}</div>
              <h3 style={{ fontSize: "1.125rem", color: "var(--text)", marginBottom: 4 }}>
                {f.title}
              </h3>
              <p style={{ color: "var(--text-muted)", fontSize: "0.875rem" }}>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Categorías */}
      <section>
        <h2 style={{ fontSize: "2rem", marginBottom: "1.5rem", color: "var(--text)" }}>
          Explorar categorías
        </h2>
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(150px, 1fr))",
          gap: 12,
        }}>
          {CATEGORIES.map(cat => (
            <Link key={cat.slug} href={`/products?category=${cat.slug}`} className="category-card">
              <span style={{ fontSize: "2.5rem" }}>{cat.emoji}</span>
              <span style={{
                fontFamily: "'Nunito Sans', sans-serif",
                fontWeight: 600,
                fontSize: "0.875rem",
                color: "var(--text)",
              }}>
                {cat.label}
              </span>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}
