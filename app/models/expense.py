# app/models/expense.py

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from bson import ObjectId
from .user import PyObjectId

class Category(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    BILLS = "bills"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    HEALTH = "health"
    EDUCATION = "education"
    OTHER = "other"

class Expense(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    title: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    category: Category
    date: datetime = Field(default_factory=datetime.utcnow)
    description: Optional[str] = Field(None, max_length=500)
    receipt_image: Optional[str] = None
    location: Optional[str] = None
    is_recurring: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)  # ✅ نضيف
    updated_at: datetime = Field(default_factory=datetime.utcnow)  # ✅ نضيف

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        schema_extra = {
            "example": {
                "title": "غداء في المطعم",
                "amount": 120.50,
                "category": "food",
                "description": "غداء عمل مع الزملاء"
            }
        }

class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    category: Category
    date: Optional[datetime] = None
    description: Optional[str] = None
    receipt_image: Optional[str] = None
    location: Optional[str] = None
    is_recurring: bool = False

class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[Category] = None
    date: Optional[datetime] = None
    description: Optional[str] = None
    location: Optional[str] = None
    is_recurring: Optional[bool] = None