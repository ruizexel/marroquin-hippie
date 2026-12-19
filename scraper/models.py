from pydantic import BaseModel
from typing import Optional


class RawProduct(BaseModel):
    source: str
    external_id: str
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    category: Optional[str] = None
    supplier_price: float
    shipping_cost: float = 0.0
