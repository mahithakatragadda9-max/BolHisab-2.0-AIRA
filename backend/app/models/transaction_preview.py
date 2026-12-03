
from sqlalchemy import Column, Integer, String, DateTime, Numeric, JSON
from sqlalchemy.sql import func

from backend.app.database import Base


class TransactionPreview(Base):
    __tablename__ = "transaction_previews"

    id = Column(Integer, primary_key=True, index=True)

    preview_token = Column(String(64), unique=True, nullable=False, index=True)
    customer_id = Column(Integer, nullable=False)

    items = Column(JSON, nullable=False)

    total_amount = Column(Numeric(12, 2), nullable=False)
    paid_amount = Column(Numeric(12, 2), nullable=False)
    balance_amount = Column(Numeric(12, 2), nullable=False)

    status = Column(
    String(20),
    nullable=False,
    default="pending",
    index=True
    )
    approved_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
