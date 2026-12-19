import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DropShop",
  description: "Encuentra los mejores productos al mejor precio",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body className="bg-gray-50 text-gray-900 min-h-screen">
        <header className="bg-white border-b shadow-sm sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
            <a href="/" className="text-xl font-bold text-indigo-600">DropShop</a>
            <nav className="flex gap-6 text-sm font-medium text-gray-600">
              <a href="/" className="hover:text-indigo-600 transition-colors">Inicio</a>
              <a href="/products" className="hover:text-indigo-600 transition-colors">Productos</a>
              <a href="/cart" className="hover:text-indigo-600 transition-colors">Carrito</a>
            </nav>
          </div>
        </header>
        <main className="max-w-7xl mx-auto px-4 py-8">{children}</main>
        <footer className="mt-16 border-t py-8 text-center text-sm text-gray-400">
          © 2024 DropShop — Todos los derechos reservados
        </footer>
      </body>
    </html>
  );
}
