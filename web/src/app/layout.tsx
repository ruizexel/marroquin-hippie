import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Art Hoe Shop",
  description: "Los mejores productos al mejor precio",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body style={{ backgroundColor: "var(--bg)", color: "var(--text)" }}>

        <header style={{
          backgroundColor: "var(--surface)",
          borderBottom: "2px solid var(--border)",
          position: "sticky",
          top: 0,
          zIndex: 50,
          boxShadow: "0 2px 8px rgba(58,43,30,0.08)"
        }}>
          <div style={{
            maxWidth: 1200,
            margin: "0 auto",
            padding: "0 1.5rem",
            height: 64,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between"
          }}>
            <a href="/" style={{
              fontFamily: "'Playfair Display', serif",
              fontSize: "1.5rem",
              fontWeight: 700,
              color: "var(--primary)",
              textDecoration: "none",
            }}>
              🌻 Art Hoe Shop
            </a>

            <nav style={{ display: "flex", gap: 24 }}>
              <a href="/"         className="nav-link">Inicio</a>
              <a href="/products" className="nav-link">Productos</a>
            </nav>
          </div>
        </header>

        <main style={{ maxWidth: 1200, margin: "0 auto", padding: "2rem 1rem" }}>
          {children}
        </main>

        <footer style={{
          marginTop: 64,
          borderTop: "2px solid var(--border)",
          backgroundColor: "var(--surface-strong)",
          padding: "2rem 1rem",
          textAlign: "center",
          fontFamily: "'Nunito Sans', sans-serif",
          fontSize: "0.75rem",
          letterSpacing: "0.06em",
          textTransform: "uppercase",
          color: "var(--text-muted)"
        }}>
          🌻 Art Hoe Shop — Hecho con ❤️ y pintura
        </footer>

      </body>
    </html>
  );
}
