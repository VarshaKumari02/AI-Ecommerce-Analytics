from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class CustomerBase(BaseModel):
    name: str = Field(..., max_length=255)
    email: EmailStr
    city: Optional[str] = Field(None, max_length=100)

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase):
    id: int

    model_config = {
        "from_attributes": True
    }
