# app/api/expenses.py

from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional
from datetime import datetime, timedelta
from bson import ObjectId

from ..models.expense import ExpenseCreate, ExpenseUpdate, Category
from ..services.auth_service import AuthService
from ..services.budget_service import BudgetService  # ✅ أضف هذا الاستيراد
from ..config.database import Database

router = APIRouter(prefix="/expenses", tags=["expenses"], redirect_slashes=False)

@router.post("/")
async def create_expense(
    expense_data: ExpenseCreate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """إضافة مصروف جديد"""
    
    now = datetime.utcnow()
    
    print(f"📝 إضافة مصروف جديد: {expense_data.title} - {expense_data.amount} - {expense_data.category.value}")
    
    expense_dict = {
        "user_id": ObjectId(user_id),
        "title": expense_data.title,
        "amount": expense_data.amount,
        "category": expense_data.category.value,
        "date": expense_data.date or now,
        "description": expense_data.description,
        "receipt_image": expense_data.receipt_image,
        "location": expense_data.location,
        "is_recurring": expense_data.is_recurring,
        "created_at": now,
        "updated_at": now,
    }
    
    # ✅ حفظ المصروف
    result = await Database.get_collection("expenses").insert_one(expense_dict)
    print(f"✅ تم حفظ المصروف في قاعدة البيانات: {result.inserted_id}")
    
    # ✅ تحديث الميزانية
    try:
        await BudgetService.update_budget_spent(
            user_id, 
            expense_data.category.value, 
            expense_data.amount
        )
        print(f"✅ تم تحديث الميزانية للفئة: {expense_data.category.value}")
    except Exception as e:
        print(f"❌ فشل تحديث الميزانية: {e}")
    
    return {
        "message": "✅ تم إضافة المصروف بنجاح",
        "expense_id": str(result.inserted_id)
    }

@router.get("/")
async def get_expenses(
    user_id: str = Depends(AuthService.get_current_user),
    category: Optional[Category] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0)
):
    """جلب مصاريف المستخدم مع فلترة"""
    
    query = {"user_id": ObjectId(user_id)}
    
    if category:
        query["category"] = category.value
    
    if start_date or end_date:
        query["date"] = {}
        if start_date:
            query["date"]["$gte"] = start_date
        if end_date:
            query["date"]["$lte"] = end_date
    
    expenses = await Database.get_collection("expenses")\
        .find(query)\
        .sort("date", -1)\
        .skip(skip)\
        .limit(limit)\
        .to_list(length=limit)
    
    # تحويل ObjectId إلى string وإضافة created_at و updated_at لو مش موجودين
    for expense in expenses:
        expense["_id"] = str(expense["_id"])
        expense["user_id"] = str(expense["user_id"])
        if "created_at" not in expense:
            expense["created_at"] = expense["date"]
        if "updated_at" not in expense:
            expense["updated_at"] = expense["date"]
    
    total = await Database.get_collection("expenses").count_documents(query)
    
    return {
        "expenses": expenses,
        "total": total,
        "limit": limit,
        "skip": skip
    }

@router.get("/{expense_id}")
async def get_expense(
    expense_id: str,
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب مصروف محدد"""
    
    expense = await Database.get_collection("expenses").find_one(
        {"_id": ObjectId(expense_id), "user_id": ObjectId(user_id)}
    )
    
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="المصروف غير موجود"
        )
    
    expense["_id"] = str(expense["_id"])
    expense["user_id"] = str(expense["user_id"])
    
    # إضافة created_at و updated_at لو مش موجودين
    if "created_at" not in expense:
        expense["created_at"] = expense["date"]
    if "updated_at" not in expense:
        expense["updated_at"] = expense["date"]
    
    return expense

@router.put("/{expense_id}")
async def update_expense(
    expense_id: str,
    expense_data: ExpenseUpdate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """تحديث مصروف"""
    
    existing = await Database.get_collection("expenses").find_one(
        {"_id": ObjectId(expense_id), "user_id": ObjectId(user_id)}
    )
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="المصروف غير موجود"
        )
    
    update_data = expense_data.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    if "category" in update_data:
        update_data["category"] = update_data["category"].value
    
    await Database.get_collection("expenses").update_one(
        {"_id": ObjectId(expense_id)},
        {"$set": update_data}
    )
    
    return {"message": "✅ تم تحديث المصروف بنجاح"}

@router.delete("/{expense_id}")
async def delete_expense(
    expense_id: str,
    user_id: str = Depends(AuthService.get_current_user)
):
    """حذف مصروف"""
    
    result = await Database.get_collection("expenses").delete_one(
        {"_id": ObjectId(expense_id), "user_id": ObjectId(user_id)}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="المصروف غير موجود"
        )
    
    return {"message": "✅ تم حذف المصروف بنجاح"}

@router.get("/summary/dashboard")
async def get_dashboard_summary(
    user_id: str = Depends(AuthService.get_current_user)
):
    """إحصائيات لوحة التحكم"""
    
    now = datetime.utcnow()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # حساب نهاية الشهر
    if start_of_month.month == 12:
        end_of_month = start_of_month.replace(year=start_of_month.year + 1, month=1)
    else:
        end_of_month = start_of_month.replace(month=start_of_month.month + 1)
    end_of_month = end_of_month - timedelta(microseconds=1)
    
    # مصاريف الشهر الحالي
    current_month_expenses = await Database.get_collection("expenses").find({
        "user_id": ObjectId(user_id),
        "date": {"$gte": start_of_month, "$lte": end_of_month}
    }).to_list(length=None)
    
    total_spent = sum(e["amount"] for e in current_month_expenses)
    
    # التوزيع حسب الفئة
    category_distribution = {}
    for expense in current_month_expenses:
        cat = expense["category"]
        category_distribution[cat] = category_distribution.get(cat, 0) + expense["amount"]
    
    # أعلى فئة
    top_category = max(category_distribution.items(), key=lambda x: x[1])[0] if category_distribution else None
    
    # مصاريف الشهر الماضي
    last_month_start = (start_of_month - timedelta(days=1)).replace(day=1)
    last_month_end = start_of_month - timedelta(microseconds=1)
    
    last_month_expenses = await Database.get_collection("expenses").find({
        "user_id": ObjectId(user_id),
        "date": {"$gte": last_month_start, "$lte": last_month_end}
    }).to_list(length=None)
    
    last_month_total = sum(e["amount"] for e in last_month_expenses)
    
    # نسبة التغيير
    change_percentage = ((total_spent - last_month_total) / last_month_total * 100) if last_month_total > 0 else 0
    
    return {
        "total_spent": total_spent,
        "top_category": top_category,
        "category_distribution": category_distribution,
        "change_percentage": round(change_percentage, 2),
        "last_month_total": last_month_total,
        "expense_count": len(current_month_expenses),
        "month_range": {
            "start": start_of_month.isoformat(),
            "end": end_of_month.isoformat()
        }
    }