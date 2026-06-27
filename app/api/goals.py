# app/api/goals.py

from fastapi import APIRouter, HTTPException, Depends
from ..models.goal import GoalCreate, GoalUpdate
from ..services.auth_service import AuthService
from ..services.goal_service import GoalService

router = APIRouter(prefix="/goals", tags=["goals"])

@router.post("/")
async def create_goal(
    data: GoalCreate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """إنشاء هدف جديد"""
    goal_id = await GoalService.create_goal(user_id, data.dict())
    return {"message": "✅ تم إنشاء الهدف", "id": goal_id}

@router.get("/")
async def get_goals(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب كل الأهداف"""
    return await GoalService.get_user_goals(user_id)

@router.put("/{goal_id}")
async def update_goal(
    goal_id: str,
    data: GoalUpdate,
    user_id: str = Depends(AuthService.get_current_user)
):
    """تحديث هدف"""
    success = await GoalService.update_goal(goal_id, user_id, data.dict(exclude_unset=True))
    if not success:
        raise HTTPException(status_code=404, detail="الهدف غير موجود")
    return {"message": "✅ تم تحديث الهدف"}

@router.delete("/{goal_id}")
async def delete_goal(
    goal_id: str,
    user_id: str = Depends(AuthService.get_current_user)
):
    """حذف هدف"""
    success = await GoalService.delete_goal(goal_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="الهدف غير موجود")
    return {"message": "✅ تم حذف الهدف"}

@router.post("/{goal_id}/savings")
async def add_savings(
    goal_id: str,
    amount: float,
    user_id: str = Depends(AuthService.get_current_user)
):
    """إضافة مبلغ مدخر للهدف"""
    success = await GoalService.add_savings(goal_id, user_id, amount)
    if not success:
        raise HTTPException(status_code=404, detail="الهدف غير موجود")
    return {"message": f"✅ تم إضافة {amount} ج.م للهدف"}