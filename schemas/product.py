from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional

class ProductBase(BaseModel):
    name: str = Field(..., max_length=255)
    category_id: Optional[int] = None
    price: Decimal = Field(..., ge=0.00)
    stock: int = Field(0, ge=0)

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int

    model_config = {
        "from_attributes": True
    }
