"""
Motor de precios para dropshipping.

Estrategias disponibles:
  - margin      : precio = costo * (1 + margen%)
  - competitive : precio = min(competencia, costo * (1 + margen_min%))
  - psychological: redondea a .99 o .95
"""
from dataclasses import dataclass
from typing import Literal
import math


Strategy = Literal["margin", "competitive", "psychological"]


@dataclass
class PricingConfig:
    strategy: Strategy = "margin"
    margin_pct: float = 40.0          # margen deseado en %
    min_margin_pct: float = 15.0      # margen mínimo aceptable en %
    tax_rate: float = 0.0             # IVA u otro impuesto en %
    platform_fee_pct: float = 0.0     # comisión de la plataforma en %
    psychological: bool = True        # terminar en .99


@dataclass
class PriceResult:
    supplier_price: float
    shipping_cost: float
    sell_price: float
    margin_pct: float
    margin_usd: float
    competitor_price: float | None


def _apply_psychological(price: float) -> float:
    """Redondea al entero superior y resta 0.01."""
    return math.ceil(price) - 0.01


def calculate(
    supplier_price: float,
    shipping_cost: float = 0.0,
    competitor_price: float | None = None,
    config: PricingConfig | None = None,
) -> PriceResult:
    cfg = config or PricingConfig()

    base = supplier_price + shipping_cost

    # Ajuste por impuestos y fees sobre el precio de venta (iterativo una vez)
    # sell = base / (1 - fee% - tax%) * (1 + margin%)  — aproximación directa
    overhead = (cfg.platform_fee_pct + cfg.tax_rate) / 100
    gross_margin = cfg.margin_pct / 100

    if overhead >= 1.0:
        raise ValueError("La suma de fees e impuestos supera el 100%")

    # Precio base con margen
    sell_price = (base * (1 + gross_margin)) / max(1 - overhead, 0.01)

    if cfg.strategy == "competitive" and competitor_price is not None:
        min_acceptable = (base * (1 + cfg.min_margin_pct / 100)) / max(1 - overhead, 0.01)
        # Intentar estar un 2% por debajo del competidor, sin bajar del mínimo
        competitive_target = competitor_price * 0.98
        sell_price = max(competitive_target, min_acceptable)

    if cfg.psychological:
        sell_price = _apply_psychological(sell_price)

    margin_usd = sell_price - base
    real_margin_pct = (margin_usd / sell_price * 100) if sell_price > 0 else 0.0

    return PriceResult(
        supplier_price=supplier_price,
        shipping_cost=shipping_cost,
        sell_price=round(sell_price, 2),
        margin_pct=round(real_margin_pct, 2),
        margin_usd=round(margin_usd, 2),
        competitor_price=competitor_price,
    )
