# app/services/recommendations.py

from datetime import datetime, timedelta
from typing import Dict, Any, List
from bson import ObjectId
from ..config.database import Database

class RecommendationsService:
    
    @staticmethod
    async def get_recommendations(user_id: str) -> Dict[str, Any]:
        """جلب نصائح مالية ذكية"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # 1. جلب مصاريف الشهر الحالي
        current_expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        # 2. جلب مصاريف الشهر الماضي
        last_month_start = (start_of_month - timedelta(days=1)).replace(day=1)
        last_month_end = start_of_month - timedelta(microseconds=1)
        last_expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": last_month_start, "$lte": last_month_end}
        }).to_list(length=None)
        
        # 3. تحليل المصاريف
        current_total = sum(e["amount"] for e in current_expenses)
        last_total = sum(e["amount"] for e in last_expenses)
        
        # 4. التوزيع حسب الفئة
        current_categories = {}
        for expense in current_expenses:
            cat = expense["category"]
            current_categories[cat] = current_categories.get(cat, 0) + expense["amount"]
        
        last_categories = {}
        for expense in last_expenses:
            cat = expense["category"]
            last_categories[cat] = last_categories.get(cat, 0) + expense["amount"]
        
        # 5. حساب التغييرات
        recommendations = []
        
        # مقارنة عامة
        if current_total > 0 and last_total > 0:
            change_percentage = ((current_total - last_total) / last_total) * 100
            if change_percentage > 20:
                recommendations.append({
                    "type": "warning",
                    "title": "📈 مصاريفك ارتفعت بشكل كبير!",
                    "description": f"مصاريفك زادت {change_percentage:.1f}% عن الشهر الماضي",
                    "advice": "راجع مصاريفك وحدد النفقات غير الضرورية"
                })
            elif change_percentage > 10:
                recommendations.append({
                    "type": "info",
                    "title": "📊 مصاريفك في ازدياد",
                    "description": f"زيادة {change_percentage:.1f}% عن الشهر الماضي",
                    "advice": "حاول تقليل النفقات اليومية بنسبة 5%"
                })
            elif change_percentage < -10:
                recommendations.append({
                    "type": "success",
                    "title": "🎉 ممتاز! مصاريفك قلت!",
                    "description": f"انخفاض {abs(change_percentage):.1f}% عن الشهر الماضي",
                    "advice": "استمر على هذا النهج المالي"
                })
        
        # تحليل الفئات
        for category, amount in current_categories.items():
            last_amount = last_categories.get(category, 0)
            if last_amount > 0:
                cat_change = ((amount - last_amount) / last_amount) * 100
                if cat_change > 30:
                    recommendations.append({
                        "type": "warning",
                        "title": f"⚠️ ارتفاع في مصاريف {category}",
                        "description": f"زيادة {cat_change:.1f}% في {category}",
                        "advice": f"حاول تقليل مصاريف {category} بنسبة 15%"
                    })
        
        # نصائح للتوفير
        if current_total > 0:
            # متوسط الإنفاق اليومي
            days_in_month = (now - start_of_month).days + 1
            daily_avg = current_total / days_in_month
            if daily_avg > 200:
                recommendations.append({
                    "type": "tip",
                    "title": "💰 توفير يومي",
                    "description": f"متوسط إنفاقك اليومي {daily_avg:.2f} ج.م",
                    "advice": "وفر 20 ج.م يومياً = توفير 600 ج.م شهرياً"
                })
        
        # نصائح عامة
        if len(recommendations) < 3:
            recommendations.append({
                "type": "tip",
                "title": "💡 نصائح مالية",
                "description": "تتبع مصاريفك يساعدك على التحكم فيها",
                "advice": "استخدم التطبيق يومياً لتسجيل كل المصاريف"
            })
        
        # ترتيب النصائح
        priority_order = {"warning": 0, "info": 1, "tip": 2, "success": 3}
        recommendations.sort(key=lambda x: priority_order.get(x.get("type", "tip"), 4))
        
        return {
            "current_month_total": round(current_total, 2),
            "last_month_total": round(last_total, 2),
            "change_percentage": round(((current_total - last_total) / last_total * 100) if last_total > 0 else 0, 1),
            "recommendations": recommendations
        }