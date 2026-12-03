
from pydantic import BaseModel, Field
from typing import Optional


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=10, max_length=15)
    address: Optional[str] = None


class CustomerResponse(BaseModel):
    id: int
    name: str
    phone: str
    address: Optional[str] = None
    is_active: bool

    model_config = {"from_attributes": True}
