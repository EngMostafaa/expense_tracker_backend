# app/models/budget.py

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId
from .expense import Category

class Budget(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    category: str  # food, transport, bills, etc.
    amount: float = Field(..., gt=0)
    spent: float = 0.0
    period: str = "monthly"
    start_date: datetime = Field(default_factory=datetime.utcnow)
    end_date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class BudgetCreate(BaseModel):
    category: str
    amount: float = Field(..., gt=0)
    period: str = "monthly"

class BudgetUpdate(BaseModel):
    amount: Optional[float] = None
    period: Optional[str] = None