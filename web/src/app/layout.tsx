import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Marroquín",
  description: "Tienda online de productos seleccionados",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <header className="site-header">
          <div className="container header-inner">
            <a href="/" className="logo">Marroquín</a>
            <nav className="site-nav">
              <a href="/"         className="nav-link">Inicio</a>
              <a href="/products" className="nav-link">Tienda</a>
              <a href="/rankings" className="nav-link">Ranking</a>
            </nav>
          </div>
        </header>

        <main className="container page-main">
          {children}
        </main>

        <footer className="site-footer">
          <div className="container">
            <span>Marroquín &copy; 2024</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
