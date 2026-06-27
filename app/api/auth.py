# app/api/auth.py

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from bson import ObjectId
from ..models.user import UserUpdate

from ..models.user import UserCreate, UserLogin
from ..services.auth_service import AuthService
from ..config.database import Database

# ✅ تأكد من وجود هذا السطر
router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register")
async def register(user_data: UserCreate):
    """تسجيل مستخدم جديد"""
    
    # التحقق من وجود البريد الإلكتروني
    existing_user = await Database.get_collection("users").find_one(
        {"email": user_data.email}
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="البريد الإلكتروني مستخدم بالفعل"
        )
    
    # التحقق من وجود اسم المستخدم
    existing_username = await Database.get_collection("users").find_one(
        {"username": user_data.username}
    )
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="اسم المستخدم موجود بالفعل"
        )
    
    # تشفير كلمة المرور
    hashed_password = AuthService.hash_password(user_data.password)
    
    # إنشاء المستخدم
    user_dict = {
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": hashed_password,
        "full_name": user_data.full_name,
        "monthly_income": user_data.monthly_income,
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    result = await Database.get_collection("users").insert_one(user_dict)
    
    return {
        "message": "✅ تم إنشاء الحساب بنجاح",
        "user_id": str(result.inserted_id)
    }

@router.post("/login")
async def login(login_data: UserLogin):
    """تسجيل الدخول"""
    
    # البحث عن المستخدم
    user = await Database.get_collection("users").find_one(
        {"email": login_data.email}
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="البريد الإلكتروني أو كلمة المرور غير صحيحة"
        )
    
    # التحقق من كلمة المرور
    if not AuthService.verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="البريد الإلكتروني أو كلمة المرور غير صحيحة"
        )
    
    # إنشاء التوكن
    token = AuthService.create_access_token(
        data={"user_id": str(user["_id"]), "email": user["email"]}
    )
    
    return {
        "message": "✅ تم تسجيل الدخول بنجاح",
        "token": token,
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "full_name": user.get("full_name"),
            "monthly_income": user.get("monthly_income", 0)
        }
    }

@router.get("/me")
async def get_current_user_route(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب بيانات المستخدم الحالي"""
    
    user = await Database.get_collection("users").find_one(
        {"_id": ObjectId(user_id)}
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="المستخدم غير موجود"
        )
    
    return {
        "id": str(user["_id"]),
        "username": user["username"],
        "email": user["email"],
        "full_name": user.get("full_name"),
        "monthly_income": user.get("monthly_income", 0),
        "created_at": user["created_at"]
    }
@router.put("/profile")
async def update_profile(
    user_data: UserUpdate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """تحديث بيانات المستخدم"""
    
    update_data = user_data.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    result = await Database.get_collection("users").update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="المستخدم غير موجود"
        )
    
    # جلب البيانات المحدثة
    user = await Database.get_collection("users").find_one(
        {"_id": ObjectId(user_id)}
    )
    
    return {
        "message": "✅ تم تحديث الملف الشخصي بنجاح",
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "full_name": user.get("full_name"),
            "monthly_income": user.get("monthly_income", 0),
            "created_at": user["created_at"]
        }
    }