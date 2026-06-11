from pydantic import BaseModel
from decimal import Decimal
from typing import Optional

class CategoryRevenueReport(BaseModel):
    category_name: str
    total_revenue: Decimal

    model_config = {
        "from_attributes": True
    }

class TopSpenderReport(BaseModel):
    customer_name: str
    email: str
    total_orders: int
    total_spent: Decimal

    model_config = {
        "from_attributes": True
    }

class ProductRatingReport(BaseModel):
    product_name: str
    average_rating: Optional[float] = None
    review_count: int

    model_config = {
        "from_attributes": True
    }
