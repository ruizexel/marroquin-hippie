"use client";

import { useState } from "react";
import useSWR from "swr";
import Image from "next/image";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const fetcher = (url: string) => fetch(url).then((r) => r.json());

const CATEGORIES = [
  { slug: "",            label: "Todos" },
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

export default function ProductsPage() {
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(0);
  const limit = 20;

  const url = `${API}/products?limit=${limit}&offset=${page * limit}${category ? `&category=${category}` : ""}`;
  const { data, isLoading } = useSWR<Product[]>(url, fetcher);

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Productos</h1>

      {/* Filtros */}
      <div className="flex gap-2 flex-wrap mb-8">
        {CATEGORIES.map((c) => (
          <button
            key={c.slug}
            onClick={() => { setCategory(c.slug); setPage(0); }}
            className={`px-4 py-1.5 rounded-full text-sm font-medium border transition-colors
              ${category === c.slug
                ? "bg-indigo-600 text-white border-indigo-600"
                : "bg-white text-gray-600 border-gray-200 hover:border-indigo-400"
              }`}
          >
            {c.label}
          </button>
        ))}
      </div>

      {/* Grid */}
      {isLoading ? (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="bg-gray-200 rounded-xl h-64 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          {(data ?? []).map((p) => (
            <Link
              key={p.id}
              href={`/products/${p.id}`}
              className="bg-white rounded-xl border shadow-sm overflow-hidden hover:shadow-md hover:border-indigo-300 transition-all"
            >
              <div className="relative h-48 bg-gray-100">
                {p.image_url ? (
                  <Image
                    src={p.image_url}
                    alt={p.title}
                    fill
                    className="object-contain p-2"
                    unoptimized
                  />
                ) : (
                  <div className="flex items-center justify-center h-full text-4xl">📦</div>
                )}
              </div>
              <div className="p-3">
                <p className="text-sm font-medium line-clamp-2 mb-1">{p.title}</p>
                {p.sell_price ? (
                  <p className="text-indigo-600 font-bold">${p.sell_price.toFixed(2)}</p>
                ) : (
                  <p className="text-gray-400 text-sm">Sin precio</p>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* Paginación */}
      <div className="mt-10 flex gap-3 justify-center">
        <button
          onClick={() => setPage((p) => Math.max(0, p - 1))}
          disabled={page === 0}
          className="px-4 py-2 rounded-lg border text-sm disabled:opacity-40"
        >
          ← Anterior
        </button>
        <span className="px-4 py-2 text-sm text-gray-500">Página {page + 1}</span>
        <button
          onClick={() => setPage((p) => p + 1)}
          disabled={!data || data.length < limit}
          className="px-4 py-2 rounded-lg border text-sm disabled:opacity-40"
        >
          Siguiente →
        </button>
      </div>
    </div>
  );
}
