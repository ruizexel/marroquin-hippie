import Link from "next/link";

const CATEGORIES = [
  { slug: "electronics", label: "Electrónica", emoji: "📱" },
  { slug: "fashion",     label: "Moda",        emoji: "👗" },
  { slug: "home",        label: "Hogar",       emoji: "🏠" },
  { slug: "beauty",      label: "Belleza",     emoji: "💄" },
  { slug: "sports",      label: "Deportes",    emoji: "⚽" },
  { slug: "toys",        label: "Juguetes",    emoji: "🧸" },
];

export default function Home() {
  return (
    <div>
      {/* Hero */}
      <section className="text-center py-16">
        <h1 className="text-4xl font-extrabold text-indigo-700 mb-4">
          Los mejores productos, al mejor precio
        </h1>
        <p className="text-lg text-gray-500 mb-8">
          Seleccionamos los más vendidos del mundo y los traemos para ti.
        </p>
        <Link
          href="/products"
          className="bg-indigo-600 text-white px-8 py-3 rounded-full font-semibold hover:bg-indigo-700 transition-colors"
        >
          Ver productos →
        </Link>
      </section>

      {/* Categorías */}
      <section>
        <h2 className="text-2xl font-bold mb-6">Categorías</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
          {CATEGORIES.map((cat) => (
            <Link
              key={cat.slug}
              href={`/products?category=${cat.slug}`}
              className="bg-white rounded-xl shadow-sm border p-6 flex flex-col items-center gap-2 hover:shadow-md hover:border-indigo-300 transition-all"
            >
              <span className="text-4xl">{cat.emoji}</span>
              <span className="font-medium text-sm">{cat.label}</span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
