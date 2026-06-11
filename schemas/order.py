from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime
from typing import List

class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0.00)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItem(OrderItemBase):
    id: int
    order_id: int

    model_config = {
        "from_attributes": True
    }


class OrderBase(BaseModel):
    customer_id: int
    total_amount: Decimal = Field(Decimal("0.00"), ge=0.00)

class OrderCreate(OrderBase):
    order_items: List[OrderItemCreate]

class Order(OrderBase):
    id: int
    order_date: datetime
    order_items: List[OrderItem] = []

    model_config = {
        "from_attributes": True
    }
