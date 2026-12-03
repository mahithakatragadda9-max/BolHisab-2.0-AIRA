
from decimal import Decimal

from pydantic import BaseModel, Field


class StockUpdatePreviewRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity_to_add: Decimal = Field(gt=0)


class StockUpdateApprovalRequest(BaseModel):
    confirm: bool = Field(
        description="Must be true to approve the stock update"
    )
