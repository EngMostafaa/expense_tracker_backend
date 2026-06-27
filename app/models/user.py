# app/models/user.py

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

# تحويل ObjectId لـ string والعكس
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("معرف غير صالح")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        """بديل __modify_schema__ في Pydantic V2"""
        json_schema = handler(core_schema)
        json_schema.update(type="string")
        return json_schema

# نموذج المستخدم الرئيسي
class User(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password_hash: str
    full_name: Optional[str] = None
    monthly_income: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# نموذج إنشاء مستخدم جديد
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    monthly_income: float = 0.0

# نموذج تسجيل الدخول
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# نموذج الرد (بيانات المستخدم)
class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    monthly_income: float
    created_at: datetime

    class Config:
        json_encoders = {ObjectId: str}

# ✅ نموذج تحديث المستخدم (خارج UserResponse)
class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = None
    monthly_income: Optional[float] = None