
from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.sql import func

from backend.app.database import Base


class StockUpdatePreview(Base):
    __tablename__ = "stock_update_previews"

    id = Column(Integer, primary_key=True, index=True)

    preview_token = Column(
        String(64),
        unique=True,
        nullable=False,
        index=True
    )

    product_id = Column(Integer, nullable=False)
    current_stock = Column(Float, nullable=False)
    quantity_to_add = Column(Float, nullable=False)
    proposed_stock = Column(Float, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="pending",
        index=True
    )

    expires_at = Column(DateTime(timezone=True), nullable=False)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
