# app/services/recurring_service.py

from datetime import datetime, timedelta
from bson import ObjectId
from ..config.database import Database

class RecurringService:
    
    @staticmethod
    async def create_recurring_expense(user_id: str, data: dict):
        """إنشاء مصروف متكرر"""
        now = datetime.utcnow()
        
        # حساب موعد التنفيذ التالي
        next_date = RecurringService._calculate_next_date(
            data["start_date"],
            data["frequency"],
            data.get("day_of_month", 1)
        )
        
        recurring_dict = {
            "user_id": ObjectId(user_id),
            "title": data["title"],
            "amount": data["amount"],
            "category": data["category"].value,
            "description": data.get("description"),
            "frequency": data["frequency"],
            "day_of_month": data.get("day_of_month", 1),
            "start_date": data["start_date"],
            "end_date": data.get("end_date"),
            "is_active": True,
            "last_executed": None,
            "next_execution": next_date,
            "created_at": now,
            "updated_at": now
        }
        
        result = await Database.get_collection("recurring_expenses").insert_one(recurring_dict)
        return str(result.inserted_id)
    
    @staticmethod
    async def get_user_recurring_expenses(user_id: str):
        """جلب كل المصروفات المتكررة للمستخدم"""
        expenses = await Database.get_collection("recurring_expenses").find({
            "user_id": ObjectId(user_id)
        }).to_list(length=None)
        
        for exp in expenses:
            exp["_id"] = str(exp["_id"])
            exp["user_id"] = str(exp["user_id"])
        
        return expenses
    
    @staticmethod
    async def update_recurring_expense(expense_id: str, user_id: str, data: dict):
        """تحديث مصروف متكرر"""
        update_data = data.copy()
        update_data["updated_at"] = datetime.utcnow()
        
        if "category" in update_data:
            update_data["category"] = update_data["category"].value
        
        result = await Database.get_collection("recurring_expenses").update_one(
            {"_id": ObjectId(expense_id), "user_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        
        return result.modified_count > 0
    
    @staticmethod
    async def delete_recurring_expense(expense_id: str, user_id: str):
        """حذف مصروف متكرر"""
        result = await Database.get_collection("recurring_expenses").delete_one(
            {"_id": ObjectId(expense_id), "user_id": ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    @staticmethod
    async def execute_due_expenses():
        """تنفيذ المصروفات المتكررة المستحقة"""
        now = datetime.utcnow()
        
        # جلب المصروفات المتكررة النشطة والمستحقة
        due_expenses = await Database.get_collection("recurring_expenses").find({
            "is_active": True,
            "next_execution": {"$lte": now},
            "$or": [
                {"end_date": {"$exists": False}},
                {"end_date": {"$gte": now}}
            ]
        }).to_list(length=None)
        
        created_count = 0
        for expense in due_expenses:
            # إنشاء مصروف عادي من المتكرر
            expense_dict = {
                "user_id": expense["user_id"],
                "title": expense["title"],
                "amount": expense["amount"],
                "category": expense["category"],
                "date": now,
                "description": expense.get("description", "") + " (مصروف متكرر)",
                "receipt_image": None,
                "location": None,
                "is_recurring": True,
                "created_at": now,
                "updated_at": now
            }
            
            await Database.get_collection("expenses").insert_one(expense_dict)
            
            # تحديث موعد التنفيذ التالي
            next_date = RecurringService._calculate_next_date(
                now,
                expense["frequency"],
                expense.get("day_of_month", 1)
            )
            
            await Database.get_collection("recurring_expenses").update_one(
                {"_id": expense["_id"]},
                {"$set": {
                    "last_executed": now,
                    "next_execution": next_date,
                    "updated_at": now
                }}
            )
            
            created_count += 1
        
        return created_count
    
    @staticmethod
    def _calculate_next_date(start_date: datetime, frequency: str, day_of_month: int) -> datetime:
        """حساب موعد التنفيذ التالي"""
        now = datetime.utcnow()
        
        if frequency == "monthly":
            # الشهر القادم في نفس اليوم
            next_date = now.replace(day=day_of_month)
            if next_date <= now:
                if next_date.month == 12:
                    next_date = next_date.replace(year=next_date.year + 1, month=1)
                else:
                    next_date = next_date.replace(month=next_date.month + 1)
        elif frequency == "weekly":
            next_date = now + timedelta(days=7)
        elif frequency == "yearly":
            next_date = now.replace(year=now.year + 1)
        else:
            next_date = now + timedelta(days=30)
        
        return next_date