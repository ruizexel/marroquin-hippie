"use client";

import useSWR from "swr";
import Image from "next/image";
import { useParams } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const fetcher = (url: string) => fetch(url).then((r) => r.json());

export default function ProductPage() {
  const { id } = useParams();
  const { data: p, isLoading } = useSWR(`${API}/products/${id}`, fetcher);
  const [qty, setQty] = useState(1);
  const [added, setAdded] = useState(false);

  if (isLoading) return <div className="animate-pulse h-96 bg-gray-200 rounded-xl" />;
  if (!p || p.detail) return <p className="text-center text-gray-400 py-20">Producto no encontrado.</p>;

  const handleAddToCart = () => {
    // TODO: implementar carrito (localStorage o context)
    setAdded(true);
    setTimeout(() => setAdded(false), 2000);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-2xl shadow-sm border p-8 flex flex-col md:flex-row gap-8">
        {/* Imagen */}
        <div className="relative w-full md:w-80 h-80 flex-shrink-0 bg-gray-50 rounded-xl overflow-hidden">
          {p.image_url ? (
            <Image src={p.image_url} alt={p.title} fill className="object-contain p-4" unoptimized />
          ) : (
            <div className="flex items-center justify-center h-full text-6xl">📦</div>
          )}
        </div>

        {/* Info */}
        <div className="flex-1">
          <span className="text-xs font-medium text-indigo-500 uppercase tracking-wide">
            {p.category} · {p.source}
          </span>
          <h1 className="text-2xl font-bold mt-1 mb-4">{p.title}</h1>

          {p.sell_price ? (
            <p className="text-4xl font-extrabold text-indigo-600 mb-2">
              ${p.sell_price.toFixed(2)}
            </p>
          ) : (
            <p className="text-gray-400 mb-2">Precio no disponible</p>
          )}

          {p.margin_pct && (
            <p className="text-sm text-green-600 font-medium mb-6">
              ✓ Margen estimado: {p.margin_pct.toFixed(1)}%
            </p>
          )}

          {p.description && (
            <p className="text-sm text-gray-500 mb-6">{p.description}</p>
          )}

          {/* Cantidad + CTA */}
          <div className="flex items-center gap-4">
            <div className="flex items-center border rounded-lg overflow-hidden">
              <button onClick={() => setQty((q) => Math.max(1, q - 1))} className="px-3 py-2 hover:bg-gray-50">−</button>
              <span className="px-4 py-2 font-medium">{qty}</span>
              <button onClick={() => setQty((q) => q + 1)} className="px-3 py-2 hover:bg-gray-50">+</button>
            </div>
            <button
              onClick={handleAddToCart}
              className="flex-1 bg-indigo-600 text-white py-3 rounded-xl font-semibold hover:bg-indigo-700 transition-colors"
            >
              {added ? "✓ Agregado" : "Agregar al carrito"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
