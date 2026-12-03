
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class SaleItemRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0)


class SalePreviewRequest(BaseModel):
    customer_id: int = Field(gt=0)
    items: list[SaleItemRequest] = Field(min_length=1)
    paid_amount: Decimal = Field(default=Decimal("0"), ge=0)


class SaleItemPreview(BaseModel):
    product_id: int
    product_name: str
    quantity: Decimal
    unit_price: Decimal
    subtotal: Decimal


class SalePreviewResponse(BaseModel):
    customer_id: int
    customer_name: str
    items: list[SaleItemPreview]
    total_amount: Decimal
    paid_amount: Decimal
    balance_amount: Decimal
    payment_status: str


class SaleResponse(BaseModel):
    id: int
    customer_id: int
    total_amount: Decimal
    paid_amount: Decimal
    balance_amount: Decimal
    payment_status: str

    model_config = ConfigDict(from_attributes=True)

class SaleApprovalRequest(BaseModel):
    confirm: bool = Field(
        description="Must be true to approve and execute the transaction"
    )
