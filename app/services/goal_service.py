# app/services/goal_service.py

from datetime import datetime, timedelta
from bson import ObjectId
from ..config.database import Database

class GoalService:
    
    @staticmethod
    async def create_goal(user_id: str, data: dict):
        """إنشاء هدف جديد"""
        now = datetime.utcnow()
        
        goal_dict = {
            "user_id": ObjectId(user_id),
            "title": data["title"],
            "target_amount": data["target_amount"],
            "saved_amount": 0,
            "target_date": data["target_date"],
            "icon": data.get("icon", "🎯"),
            "is_active": True,
            "created_at": now,
            "updated_at": now
        }
        
        result = await Database.get_collection("goals").insert_one(goal_dict)
        return str(result.inserted_id)
    
    @staticmethod
    async def get_user_goals(user_id: str):
        """جلب كل أهداف المستخدم"""
        goals = await Database.get_collection("goals").find({
            "user_id": ObjectId(user_id)
        }).to_list(length=None)
        
        for goal in goals:
            goal["_id"] = str(goal["_id"])
            goal["user_id"] = str(goal["user_id"])
            
            # حساب النسبة المئوية
            if goal["target_amount"] > 0:
                goal["percentage"] = (goal["saved_amount"] / goal["target_amount"]) * 100
            else:
                goal["percentage"] = 0
            
            # حساب الوقت المتبقي
            remaining_days = (goal["target_date"] - datetime.utcnow()).days
            goal["remaining_days"] = remaining_days if remaining_days > 0 else 0
            
            # اقتراح التوفير الشهري
            months = remaining_days / 30
            remaining_amount = goal["target_amount"] - goal["saved_amount"]
            if months > 0 and remaining_amount > 0:
                goal["suggested_monthly_saving"] = remaining_amount / months
            else:
                goal["suggested_monthly_saving"] = 0
        
        return goals
    
    @staticmethod
    async def update_goal(goal_id: str, user_id: str, data: dict):
        """تحديث هدف"""
        update_data = data.copy()
        update_data["updated_at"] = datetime.utcnow()
        
        result = await Database.get_collection("goals").update_one(
            {"_id": ObjectId(goal_id), "user_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    @staticmethod
    async def delete_goal(goal_id: str, user_id: str):
        """حذف هدف"""
        result = await Database.get_collection("goals").delete_one(
            {"_id": ObjectId(goal_id), "user_id": ObjectId(user_id)}
        )
        return result.deleted_count > 0
    
    @staticmethod
    async def add_savings(goal_id: str, user_id: str, amount: float):
        """إضافة مبلغ مدخر للهدف"""
        goal = await Database.get_collection("goals").find_one({
            "_id": ObjectId(goal_id), "user_id": ObjectId(user_id)
        })
        
        if not goal:
            return False
        
        new_saved = goal.get("saved_amount", 0) + amount
        
        result = await Database.get_collection("goals").update_one(
            {"_id": ObjectId(goal_id)},
            {"$set": {
                "saved_amount": new_saved,
                "updated_at": datetime.utcnow()
            }}
        )
        return result.modified_count > 0