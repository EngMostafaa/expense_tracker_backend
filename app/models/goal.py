# app/models/goal.py

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId

class Goal(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    title: str = Field(..., min_length=3, max_length=100)
    target_amount: float = Field(..., gt=0)
    saved_amount: float = 0.0
    target_date: datetime
    icon: str = "🎯"  # أيقونة الهدف
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class GoalCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    target_amount: float = Field(..., gt=0)
    target_date: datetime
    icon: str = "🎯"

class GoalUpdate(BaseModel):
    title: Optional[str] = None
    target_amount: Optional[float] = None
    target_date: Optional[datetime] = None
    saved_amount: Optional[float] = None
    icon: Optional[str] = None
    is_active: Optional[bool] = None