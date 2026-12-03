
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.sql import func

from backend.app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    category = Column(String(100), nullable=True)

    unit = Column(String(30), nullable=False, default="piece")
    selling_price = Column(Float, nullable=False)
    cost_price = Column(Float, nullable=True)

    stock_quantity = Column(Float, nullable=False, default=0)
    low_stock_threshold = Column(Float, nullable=False, default=5)

    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
