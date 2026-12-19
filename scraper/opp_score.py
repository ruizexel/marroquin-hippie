"""
Fórmula de Puntaje de Oportunidad (opp_score) — 0 a 100
========================================================

NOTA: todo lo calculado aquí es un *estimado* basado en heurísticas.
No representa datos de ventas ni rentabilidad garantizada.

Componentes y pesos
--------------------
1. demand_norm   (40 %) — Demanda normalizada
   - MercadoLibre: sold_quantity / 1000, capped a 1.0
   - Google Trends: trend_score / 100
   - Amazon: no disponible → 0.5 por defecto

2. trend_bonus   (20 %) — Tendencia reciente
   - Solo para Google Trends: pendiente positiva suma hasta 20 pts
   - Para otras fuentes: 0

3. margin_norm   (25 %) — Margen estimado
   - Supuesto: venta a 2× el precio del proveedor (100 % markup)
   - Margen real = (precio_venta - precio_proveedor) / precio_venta
   - Se escala 0–1 con 50 % de margen = 1.0
   - (estimado) — el precio real de venta puede variar

4. rating_norm   (15 %) — Calidad percibida
   - rating / 5.0, si está disponible
   - Si no hay dato: 0.5 (neutro)

Fórmula final
-------------
opp_score = (demand_norm * 40 + trend_bonus * 20 + margin_norm * 25 + rating_norm * 15)

Rango de salida: 0–100 (float, redondeado a 1 decimal)
"""

import json
from typing import Optional


def compute(
    *,
    source:         str,
    supplier_price: float,
    price_cop:      Optional[float],
    demand_score:   Optional[float],
    trend_slope:    Optional[float] = None,
    rating:         Optional[float] = None,
) -> tuple[float, dict]:
    """
    Retorna (opp_score, detail_dict).
    detail_dict contiene cada componente para transparencia.
    """

    # 1. Demanda normalizada
    if source == "mercadolibre" and demand_score is not None:
        demand_norm = min(demand_score / 1_000.0, 1.0)
    elif source == "google_trends" and demand_score is not None:
        demand_norm = demand_score / 100.0
    elif source == "amazon" and demand_score is not None:
        demand_norm = min(demand_score / 1_000.0, 1.0)
    else:
        demand_norm = 0.4   # (estimado) no hay dato de demanda

    # 2. Tendencia
    if trend_slope is not None and trend_slope > 0:
        trend_bonus = min(trend_slope / 20.0, 1.0)   # 20 pts de slope → 100 %
    else:
        trend_bonus = 0.0

    # 3. Margen estimado (estimado)
    sell_price = price_cop or (supplier_price * 2.0)
    if sell_price > 0 and supplier_price > 0:
        margin = (sell_price - supplier_price) / sell_price
        margin_norm = min(margin / 0.5, 1.0)  # 50 % margen = score 1.0
    else:
        margin_norm = 0.3   # (estimado) sin precio real

    # 4. Calidad
    if rating is not None and rating > 0:
        rating_norm = rating / 5.0
    else:
        rating_norm = 0.5   # (estimado) sin calificación

    score = (
        demand_norm  * 40.0 +
        trend_bonus  * 20.0 +
        margin_norm  * 25.0 +
        rating_norm  * 15.0
    )
    score = round(min(max(score, 0.0), 100.0), 1)

    detail = {
        "demand_norm":  round(demand_norm, 3),
        "trend_bonus":  round(trend_bonus, 3),
        "margin_norm":  round(margin_norm, 3),
        "rating_norm":  round(rating_norm, 3),
        "weights":      {"demand": 40, "trend": 20, "margin": 25, "rating": 15},
        "note":         "Estimado. Ver scraper/opp_score.py para la fórmula completa.",
    }

    return score, detail
