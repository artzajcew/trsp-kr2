from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    name: str = Field(..., min_length = 1)
    email: EmailStr
    age: Optional[int] = Field(None, gt = 0)
    is_subscribed: Optional[bool] = Field(False)