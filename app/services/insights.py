# app/services/insights.py

from datetime import datetime, timedelta
from typing import Dict, Any, List
from bson import ObjectId
from ..config.database import Database
from collections import Counter

class InsightsService:
    
    @staticmethod
    async def get_spending_insights(user_id: str) -> Dict[str, Any]:
        """جلب تحليلات الإنفاق المتقدمة"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # 1. مصاريف الشهر الحالي
        current_month_expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        # 2. مصاريف الشهر الماضي
        last_month_start = (start_of_month - timedelta(days=1)).replace(day=1)
        last_month_end = start_of_month - timedelta(microseconds=1)
        last_month_expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": last_month_start, "$lte": last_month_end}
        }).to_list(length=None)
        
        # 3. تحليل الشهر الحالي
        current_total = sum(e["amount"] for e in current_month_expenses)
        current_count = len(current_month_expenses)
        
        # 4. التوزيع حسب الفئة
        category_amounts = {}
        for expense in current_month_expenses:
            cat = expense["category"]
            category_amounts[cat] = category_amounts.get(cat, 0) + expense["amount"]
        
        # 5. أعلى فئة
        top_category = max(category_amounts.items(), key=lambda x: x[1])[0] if category_amounts else None
        top_category_amount = category_amounts.get(top_category, 0) if top_category else 0
        
        # 6. أكثر يوم صرفاً
        daily_spending = {}
        for expense in current_month_expenses:
            day_key = expense["date"].strftime("%Y-%m-%d")
            daily_spending[day_key] = daily_spending.get(day_key, 0) + expense["amount"]
        
        top_day = max(daily_spending.items(), key=lambda x: x[1])[0] if daily_spending else None
        top_day_amount = daily_spending.get(top_day, 0) if top_day else 0
        
        # 7. متوسط الإنفاق اليومي
        days_in_month = (now - start_of_month).days + 1
        avg_daily = current_total / days_in_month if days_in_month > 0 else 0
        
        # 8. مقارنة مع الشهر الماضي
        last_month_total = sum(e["amount"] for e in last_month_expenses)
        last_month_count = len(last_month_expenses)
        
        change_percentage = ((current_total - last_month_total) / last_month_total * 100) if last_month_total > 0 else 0
        
        # 9. أيام الأسبوع
        weekday_spending = {}
        for expense in current_month_expenses:
            weekday = expense["date"].strftime("%A")
            weekday_spending[weekday] = weekday_spending.get(weekday, 0) + expense["amount"]
        
        # 10. التوزيع حسب الفئة (نسب مئوية)
        category_percentages = {}
        if current_total > 0:
            for cat, amount in category_amounts.items():
                category_percentages[cat] = (amount / current_total) * 100
        
        return {
            "current_month": {
                "total": round(current_total, 2),
                "count": current_count,
                "days": days_in_month
            },
            "last_month": {
                "total": round(last_month_total, 2),
                "count": last_month_count
            },
            "comparison": {
                "change_percentage": round(change_percentage, 1),
                "is_increased": change_percentage > 0
            },
            "top_category": {
                "name": top_category,
                "amount": round(top_category_amount, 2),
                "percentage": round(category_percentages.get(top_category, 0), 1) if top_category else 0
            },
            "top_day": {
                "date": top_day,
                "amount": round(top_day_amount, 2)
            },
            "average_daily": round(avg_daily, 2),
            "weekday_spending": weekday_spending,
            "category_distribution": category_amounts,
            "category_percentages": category_percentages
        }