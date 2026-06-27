# app/api/recurring.py

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from bson import ObjectId

from ..models.recurring_expense import RecurringExpenseCreate, RecurringExpenseUpdate
from ..services.auth_service import AuthService
from ..services.recurring_service import RecurringService

router = APIRouter(prefix="/recurring", tags=["recurring"])

@router.post("/")
async def create_recurring(
    data: RecurringExpenseCreate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """إنشاء مصروف متكرر"""
    expense_id = await RecurringService.create_recurring_expense(user_id, data.dict())
    return {"message": "✅ تم إنشاء المصروف المتكرر", "id": expense_id}

@router.get("/")
async def get_recurring(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب المصروفات المتكررة"""
    return await RecurringService.get_user_recurring_expenses(user_id)

@router.put("/{expense_id}")
async def update_recurring(
    expense_id: str,
    data: RecurringExpenseUpdate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """تحديث مصروف متكرر"""
    success = await RecurringService.update_recurring_expense(expense_id, user_id, data.dict(exclude_unset=True))
    if not success:
        raise HTTPException(status_code=404, detail="المصروف غير موجود")
    return {"message": "✅ تم تحديث المصروف المتكرر"}

@router.delete("/{expense_id}")
async def delete_recurring(
    expense_id: str,
    user_id: str = Depends(AuthService.get_current_user)
):
    """حذف مصروف متكرر"""
    success = await RecurringService.delete_recurring_expense(expense_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="المصروف غير موجود")
    return {"message": "✅ تم حذف المصروف المتكرر"}

@router.post("/execute")
async def execute_due():
    """تنفيذ المصروفات المتكررة المستحقة (يتم تشغيلها تلقائياً)"""
    count = await RecurringService.execute_due_expenses()
    return {"message": f"✅ تم إنشاء {count} مصروف متكرر"}