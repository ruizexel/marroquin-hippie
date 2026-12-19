import Link from "next/link";

const CATEGORIES = [
  { slug: "electronics", label: "Electrónica", icon: "○" },
  { slug: "fashion",     label: "Moda",        icon: "◇" },
  { slug: "home",        label: "Hogar",       icon: "□" },
  { slug: "beauty",      label: "Belleza",     icon: "△" },
  { slug: "sports",      label: "Deportes",    icon: "◎" },
  { slug: "toys",        label: "Juguetes",    icon: "◈" },
];

const FEATURES = [
  { title: "Selección curada",  desc: "Revisamos los más vendidos de cada categoría." },
  { title: "Precio competitivo", desc: "Compramos directo al proveedor." },
  { title: "Envío incluido",    desc: "Sin costos ocultos al finalizar la compra." },
];

export default function Home() {
  return (
    <>
      <section className="hero">
        <span className="hero__tag">Nueva temporada</span>
        <h1 className="hero__title">
          Productos que valen<br />
          <span style={{ color: "var(--primary)" }}>lo que cuestan</span>
        </h1>
        <p className="hero__subtitle">
          Seleccionamos los artículos más vendidos y los ofrecemos a un precio directo.
        </p>
        <Link href="/products" className="btn btn-primary">
          Ver catálogo
        </Link>
      </section>

      <div className="feature-strip">
        {FEATURES.map(f => (
          <div key={f.title} className="feature-item">
            <p className="feature-item__title">
              <strong>{f.title}</strong>
            </p>
            <p className="feature-item__desc">{f.desc}</p>
          </div>
        ))}
      </div>

      <section>
        <h2 style={{ fontSize: "1.75rem", marginBottom: "1.25rem" }}>Categorías</h2>
        <div className="cat-grid">
          {CATEGORIES.map(cat => (
            <Link key={cat.slug} href={`/products?category=${cat.slug}`} className="cat-tile">
              <span className="cat-tile__icon" aria-hidden>{cat.icon}</span>
              <span className="cat-tile__label">{cat.label}</span>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}
