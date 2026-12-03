
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    category: Optional[str] = None
    unit: str = "piece"
    selling_price: float = Field(gt=0)
    cost_price: Optional[float] = Field(default=None, gt=0)
    stock_quantity: float = Field(default=0, ge=0)
    low_stock_threshold: float = Field(default=5, ge=0)


class ProductResponse(BaseModel):
    id: int
    name: str
    category: Optional[str]
    unit: str
    selling_price: float
    cost_price: Optional[float]
    stock_quantity: float
    low_stock_threshold: float
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
