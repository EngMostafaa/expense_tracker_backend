# app/services/prediction.py

from datetime import datetime, timedelta
from typing import Dict, Any, List
from bson import ObjectId
from ..config.database import Database
import statistics

class PredictionService:
    
    @staticmethod
    async def get_expense_predictions(user_id: str) -> Dict[str, Any]:
        """توقع المصاريف للشهر القادم"""
        
        # 1. جلب آخر 6 شهور من المصاريف
        six_months_ago = datetime.utcnow() - timedelta(days=180)
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": six_months_ago}
        }).to_list(length=None)
        
        if not expenses:
            return {
                "predicted_total": 0,
                "predicted_daily_average": 0,
                "budget_alert": None,
                "recommendation": "أضف مصاريفك للحصول على توقعات دقيقة"
            }
        
        # 2. حساب المتوسط الشهري
        monthly_totals = {}
        for expense in expenses:
            month_key = expense["date"].strftime("%Y-%m")
            monthly_totals[month_key] = monthly_totals.get(month_key, 0) + expense["amount"]
        
        monthly_values = list(monthly_totals.values())
        avg_monthly = statistics.mean(monthly_values) if monthly_values else 0
        
        # 3. حساب الاتجاه (Trend)
        if len(monthly_values) >= 3:
            # توقع زيادة أو نقصان
            recent_avg = statistics.mean(monthly_values[-3:])
            older_avg = statistics.mean(monthly_values[:-3]) if len(monthly_values) > 3 else recent_avg
            trend = "increasing" if recent_avg > older_avg else "decreasing"
            trend_percentage = ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
        else:
            trend = "stable"
            trend_percentage = 0
        
        # 4. توقع الشهر القادم
        predicted_total = avg_monthly * (1 + (trend_percentage / 100))
        
        # 5. حساب متوسط الصرف اليومي
        days = (datetime.utcnow() - six_months_ago).days
        avg_daily = sum(e["amount"] for e in expenses) / days if days > 0 else 0
        
        # 6. جلب الميزانية
        budgets = await Database.get_collection("budgets").find({
            "user_id": ObjectId(user_id)
        }).to_list(length=None)
        
        total_budget = sum(b.get("amount", 0) for b in budgets)
        
        # 7. توقع الوصول للميزانية
        budget_alert = None
        if total_budget > 0:
            days_in_month = 30
            projected_total = avg_daily * days_in_month
            if projected_total > total_budget:
                days_until_budget = int(total_budget / avg_daily) if avg_daily > 0 else 0
                budget_alert = {
                    "is_exceeded": True,
                    "days_remaining": days_until_budget,
                    "projected_total": projected_total,
                    "exceed_amount": projected_total - total_budget,
                    "message": f"⚠️ من المتوقع أن تتجاوز ميزانيتك خلال {days_until_budget} يوم"
                }
            elif projected_total > total_budget * 0.8:
                days_until_budget = int(total_budget / avg_daily) if avg_daily > 0 else 0
                budget_alert = {
                    "is_exceeded": False,
                    "days_remaining": days_until_budget,
                    "projected_total": projected_total,
                    "exceed_amount": 0,
                    "message": f"⚠️ من المتوقع أن تصل لـ 80% من ميزانيتك خلال {days_until_budget} يوم"
                }
        
        # 8. نصائح استباقية
        recommendations = []
        if trend == "increasing" and trend_percentage > 10:
            recommendations.append("📈 مصاريفك في زيادة! حاول تقليل النفقات غير الضرورية")
        if budget_alert and budget_alert["is_exceeded"]:
            recommendations.append(f"💰 خفض مصاريفك اليومية إلى {total_budget / 30:.2f} ج.م لتجنب تجاوز الميزانية")
        if avg_daily > 0:
            recommendations.append(f"💡 متوسط صرفك اليومي: {avg_daily:.2f} ج.م")
        
        return {
            "predicted_total": round(predicted_total, 2),
            "predicted_daily_average": round(avg_daily, 2),
            "trend": trend,
            "trend_percentage": round(trend_percentage, 1),
            "monthly_average": round(avg_monthly, 2),
            "budget_alert": budget_alert,
            "recommendations": recommendations,
            "data_points": len(expenses)
        }