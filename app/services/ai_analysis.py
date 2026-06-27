# app/services/ai_analysis.py

import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
from bson import ObjectId
from ..config.database import Database
import openai
import json

# تفعيل OpenAI API
openai.api_key = os.getenv("OPENAI_API_KEY", "")

class AIAnalysisService:
    
    @staticmethod
    async def analyze_expenses(user_id: str) -> Dict[str, Any]:
        """تحليل المصاريف باستخدام الذكاء الاصطناعي"""
        
        # 1. جلب مصاريف آخر 3 شهور
        three_months_ago = datetime.utcnow() - timedelta(days=90)
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": three_months_ago}
        }).to_list(length=None)
        
        if not expenses:
            return {
                "insights": ["لا توجد مصاريف كافية للتحليل"],
                "advice": ["أضف مصاريفك للحصول على نصائح مخصصة"],
                "summary": {
                    "total_spent": 0,
                    "average_daily": 0,
                    "top_category": None,
                    "expense_count": 0
                }
            }
        
        # 2. تحليل البيانات
        total_spent = sum(e["amount"] for e in expenses)
        expense_count = len(expenses)
        average_daily = total_spent / 90 if total_spent > 0 else 0
        
        # 3. التوزيع حسب الفئة
        category_amounts = {}
        for expense in expenses:
            cat = expense["category"]
            category_amounts[cat] = category_amounts.get(cat, 0) + expense["amount"]
        
        # 4. أعلى فئة
        top_category = max(category_amounts.items(), key=lambda x: x[1])[0] if category_amounts else None
        
        # 5. تحليل العطلات والأيام
        weekend_spending = 0
        weekday_spending = 0
        for expense in expenses:
            if expense["date"].weekday() >= 5:
                weekend_spending += expense["amount"]
            else:
                weekday_spending += expense["amount"]
        
        # 6. إعداد البيانات للـ AI
        insights = []
        advice = []
        
        # تحليل العطلات
        if weekend_spending > weekday_spending:
            insights.append("🌙 تنفق أكثر في عطلات نهاية الأسبوع")
            advice.append("📌 حاول تخطيط ميزانية لعطلات نهاية الأسبوع")
        
        # تحليل أعلى فئة
        if top_category:
            insights.append(f"📊 أعلى فئة صرفت فيها هي: {top_category}")
            advice.append(f"💡 حاول تقليل مصاريف {top_category} بنسبة 20%")
        
        # نسبة التوفير
        savings_rate = 0
        if total_spent > 0:
            # نفترض دخل شهري 5000 (سيتم جلبها من المستخدم لاحقاً)
            estimated_income = 5000
            savings_rate = (1 - (total_spent / (estimated_income * 3))) * 100
        
        if savings_rate < 0:
            insights.append("⚠️ مصاريفك تتجاوز دخلك!")
            advice.append("🚨 راجع مصاريفك وقلل النفقات غير الضرورية")
        elif savings_rate < 20:
            insights.append("💰 نسبة توفيرك منخفضة")
            advice.append("📈 حاول توفير 20% على الأقل من دخلك")
        else:
            insights.append("🌟 نسبة توفيرك ممتازة! استمر 👍")
        
        # 7. استخدام OpenAI للحصول على نصائح إضافية (اختياري)
        ai_advice = ""
        if openai.api_key:
            try:
                prompt = f"""
                بناءً على تحليل المصاريف التالية:
                - إجمالي المصاريف: {total_spent}
                - عدد المصاريف: {expense_count}
                - أعلى فئة: {top_category}
                - مصاريف العطلات: {weekend_spending}
                - مصاريف أيام الأسبوع: {weekday_spending}
                - معدل التوفير: {savings_rate:.1f}%
                
                قدم 3 نصائح مالية مختصرة ومفيدة باللغة العربية.
                """
                
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "أنت مستشار مالي خبير"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=200,
                    temperature=0.7
                )
                ai_advice = response.choices[0].message.content
            except Exception as e:
                ai_advice = "💡 حاول توزيع مصاريفك على فئات مختلفة لتحقيق توازن مالي"
        
        return {
            "insights": insights,
            "advice": advice,
            "ai_advice": ai_advice,
            "summary": {
                "total_spent": total_spent,
                "average_daily": average_daily,
                "top_category": top_category,
                "expense_count": expense_count,
                "weekend_spending": weekend_spending,
                "weekday_spending": weekday_spending,
                "savings_rate": round(savings_rate, 1)
            }
        }