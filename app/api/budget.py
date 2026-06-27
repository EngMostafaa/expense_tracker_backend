# app/api/budget.py

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
from bson import ObjectId

from ..models.budget import BudgetCreate, BudgetUpdate
from ..services.auth_service import AuthService
from ..services.budget_service import BudgetService
from ..config.database import Database

router = APIRouter(prefix="/budget", tags=["budget"])

@router.post("/")
async def create_or_update_budget(
    budget_data: BudgetCreate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """إنشاء أو تحديث ميزانية لفئة"""
    
    existing = await Database.get_collection("budgets").find_one({
        "user_id": ObjectId(user_id),
        "category": budget_data.category
    })
    
    if existing:
        await Database.get_collection("budgets").update_one(
            {"_id": existing["_id"]},
            {"$set": {
                "amount": budget_data.amount,
                "period": budget_data.period,
                "updated_at": datetime.utcnow()
            }}
        )
        return {"message": "✅ تم تحديث الميزانية بنجاح"}
    else:
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        if start_of_month.month == 12:
            end_of_month = start_of_month.replace(year=start_of_month.year + 1, month=1)
        else:
            end_of_month = start_of_month.replace(month=start_of_month.month + 1)
        end_of_month = end_of_month - timedelta(microseconds=1)
        
        budget_dict = {
            "user_id": ObjectId(user_id),
            "category": budget_data.category,
            "amount": budget_data.amount,
            "spent": 0,
            "period": budget_data.period,
            "start_date": start_of_month,
            "end_date": end_of_month,
            "created_at": now,
            "updated_at": now
        }
        
        result = await Database.get_collection("budgets").insert_one(budget_dict)
        return {
            "message": "✅ تم إنشاء الميزانية بنجاح",
            "budget_id": str(result.inserted_id)
        }

@router.get("/status")
async def get_budget_status(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب حالة الميزانية"""
    return await BudgetService.get_budget_status(user_id)


@router.delete("/{category}")
async def delete_budget(
    category: str,
    user_id: str = Depends(AuthService.get_current_user)
):
    """حذف ميزانية فئة"""
    
    print(f"🗑️ جاري حذف الميزانية: category={category}, user_id={user_id}")
    
    result = await Database.get_collection("budgets").delete_one({
        "user_id": ObjectId(user_id),
        "category": category
    })
    
    print(f"📊 result.deleted_count = {result.deleted_count}")
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="الميزانية غير موجودة"
        )
    
    return {"message": "✅ تم حذف الميزانية بنجاح"}