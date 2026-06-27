# app/services/budget_service.py

from datetime import datetime, timedelta
from bson import ObjectId
from ..config.database import Database

class BudgetService:
    
    @staticmethod
    async def get_or_create_budget(user_id: str, category: str):
        """جلب أو إنشاء ميزانية لفئة معينة"""
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        if start_of_month.month == 12:
            end_of_month = start_of_month.replace(year=start_of_month.year + 1, month=1)
        else:
            end_of_month = start_of_month.replace(month=start_of_month.month + 1)
        end_of_month = end_of_month - timedelta(microseconds=1)
        
        print(f"🔍 البحث عن ميزانية: user_id={user_id}, category={category}")
        
        budget = await Database.get_collection("budgets").find_one({
            "user_id": ObjectId(user_id),
            "category": category,
            "start_date": {"$gte": start_of_month}
        })
        
        if not budget:
            print(f"📝 لم يتم العثور على ميزانية، سيتم إنشاء جديدة للفئة: {category}")
            budget_data = {
                "user_id": ObjectId(user_id),
                "category": category,
                "amount": 0,
                "spent": 0,
                "period": "monthly",
                "start_date": start_of_month,
                "end_date": end_of_month,
                "created_at": now,
                "updated_at": now
            }
            result = await Database.get_collection("budgets").insert_one(budget_data)
            budget = await Database.get_collection("budgets").find_one({"_id": result.inserted_id})
            print(f"✅ تم إنشاء ميزانية جديدة للفئة: {category}")
        else:
            print(f"✅ تم العثور على ميزانية للفئة: {category}")
        
        return budget
    
    @staticmethod
    async def update_budget_spent(user_id: str, category: str, amount: float):
        """تحديث المصروفات في الميزانية"""
        try:
            print(f"💰 جاري تحديث الميزانية: category={category}, amount={amount}")
            
            budget = await BudgetService.get_or_create_budget(user_id, category)
            
            if budget:
                old_spent = budget.get("spent", 0)
                new_spent = old_spent + amount
                budget_amount = budget.get("amount", 0)
                
                print(f"📊 old_spent={old_spent}, new_spent={new_spent}, budget_amount={budget_amount}")
                
                # ✅ تحديث الميزانية
                result = await Database.get_collection("budgets").update_one(
                    {"_id": budget["_id"]},
                    {"$set": {
                        "spent": new_spent,
                        "updated_at": datetime.utcnow()
                    }}
                )
                
                if result.modified_count > 0:
                    print(f"✅ تم تحديث الميزانية بنجاح: {category} - {old_spent} -> {new_spent}")
                else:
                    print(f"⚠️ لم يتم تحديث الميزانية (modified_count=0): {category}")
                
                return True
            else:
                print(f"❌ لم يتم العثور على ميزانية للفئة: {category}")
                return False
        except Exception as e:
            print(f"❌ خطأ في تحديث الميزانية: {e}")
            return False
    
    @staticmethod
    async def get_budget_status(user_id: str):
        """جلب حالة الميزانية لجميع الفئات"""
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        budgets = await Database.get_collection("budgets").find({
            "user_id": ObjectId(user_id),
            "start_date": {"$gte": start_of_month}
        }).to_list(length=None)
        
        result = []
        for budget in budgets:
            budget["_id"] = str(budget["_id"])
            budget["user_id"] = str(budget["user_id"])
            budget["percentage"] = (budget["spent"] / budget["amount"] * 100) if budget["amount"] > 0 else 0
            budget["remaining"] = budget["amount"] - budget["spent"]
            budget["is_exceeded"] = budget["spent"] > budget["amount"]
            budget["is_near_limit"] = budget["percentage"] >= 80 and budget["percentage"] < 100
            result.append(budget)
        
        return result