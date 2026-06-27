# app/models/recurring_expense.py

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId
from .expense import Category

class RecurringExpense(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    title: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    category: Category
    description: Optional[str] = None
    frequency: str = "monthly"  # monthly, weekly, yearly
    day_of_month: int = 1  # يوم التنفيذ في الشهر
    start_date: datetime
    end_date: Optional[datetime] = None
    is_active: bool = True
    last_executed: Optional[datetime] = None
    next_execution: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class RecurringExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    category: Category
    description: Optional[str] = None
    frequency: str = "monthly"
    day_of_month: int = 1
    start_date: datetime
    end_date: Optional[datetime] = None

class RecurringExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[Category] = None
    description: Optional[str] = None
    frequency: Optional[str] = None
    day_of_month: Optional[int] = None
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None