# app/services/chatbot.py

from datetime import datetime, timedelta
from typing import Dict, Any, List
from bson import ObjectId
from ..config.database import Database
import re

class ChatbotService:
    
    @staticmethod
    async def process_message(user_id: str, message: str) -> Dict[str, Any]:
        """معالجة رسالة المستخدم"""
        
        message_lower = message.lower().strip()
        
        # 1. تحديد نوع السؤال
        if "صرفت" in message_lower or "مصاريف" in message_lower or "إجمالي" in message_lower:
            return await ChatbotService._handle_expenses_query(user_id, message_lower)
        
        elif "أكل" in message_lower or "food" in message_lower:
            return await ChatbotService._handle_category_query(user_id, "food")
        
        elif "مواصلات" in message_lower or "transport" in message_lower:
            return await ChatbotService._handle_category_query(user_id, "transport")
        
        elif "فواتير" in message_lower or "bills" in message_lower:
            return await ChatbotService._handle_category_query(user_id, "bills")
        
        elif "توفير" in message_lower or "وفر" in message_lower:
            return await ChatbotService._handle_saving_advice(user_id, message_lower)
        
        elif "أعلى" in message_lower or "أكثر" in message_lower:
            return await ChatbotService._handle_top_category(user_id)
        
        elif "مرحب" in message_lower or "سلام" in message_lower or "hello" in message_lower:
            return {
                "response": "👋 مرحباً! كيف يمكنني مساعدتك اليوم؟\n\n"
                           "يمكنك سؤالي عن:\n"
                           "• إجمالي مصاريفك 📊\n"
                           "• مصاريف فئة معينة 🏷️\n"
                           "• نصائح للتوفير 💡\n"
                           "• أعلى فئة إنفاق 🏆"
            }
        
        else:
            return {
                "response": "🤔 لم أفهم سؤالك تماماً. يمكنك سؤالي عن:\n\n"
                           "• كم صرفت هذا الشهر؟\n"
                           "• كم صرفت على الأكل؟\n"
                           "• كيف أوفر فلوس؟\n"
                           "• أعلى فئة صرفت فيها؟"
            }
    
    @staticmethod
    async def _handle_expenses_query(user_id: str, message: str) -> Dict[str, Any]:
        """معالجة سؤال عن إجمالي المصاريف"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # جلب مصاريف الشهر الحالي
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        total = sum(e["amount"] for e in expenses)
        count = len(expenses)
        
        if total == 0:
            return {"response": "📭 لا توجد مصاريف مسجلة هذا الشهر"}
        
        # جلب مصاريف الشهر الماضي للمقارنة
        last_month_start = (start_of_month - timedelta(days=1)).replace(day=1)
        last_month_end = start_of_month - timedelta(microseconds=1)
        last_expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": last_month_start, "$lte": last_month_end}
        }).to_list(length=None)
        
        last_total = sum(e["amount"] for e in last_expenses)
        
        change = ""
        if last_total > 0:
            diff = ((total - last_total) / last_total) * 100
            if diff > 0:
                change = f"📈 زيادة {diff:.1f}% عن الشهر الماضي"
            elif diff < 0:
                change = f"📉 انخفاض {abs(diff):.1f}% عن الشهر الماضي"
            else:
                change = "➡️ نفس مستوى الشهر الماضي"
        
        return {
            "response": f"📊 إجمالي مصاريفك هذا الشهر: {total:.2f} ج.م\n"
                       f"📝 عدد المصاريف: {count}\n"
                       f"{change}"
        }
    
    @staticmethod
    async def _handle_category_query(user_id: str, category: str) -> Dict[str, Any]:
        """معالجة سؤال عن فئة معينة"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "category": category,
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        total = sum(e["amount"] for e in expenses)
        count = len(expenses)
        
        if total == 0:
            return {"response": f"📭 لا توجد مصاريف في فئة {category} هذا الشهر"}
        
        # الترجمة للعربية
        category_names = {
            "food": "الأكل",
            "transport": "المواصلات",
            "bills": "الفواتير",
            "entertainment": "الترفيه",
            "shopping": "التسوق",
            "health": "الصحة",
            "education": "التعليم",
            "other": "أخرى"
        }
        cat_name = category_names.get(category, category)
        
        return {
            "response": f"🍽️ مصاريف {cat_name} هذا الشهر: {total:.2f} ج.م\n"
                       f"📝 عدد المصاريف: {count}"
        }
    
    @staticmethod
    async def _handle_saving_advice(user_id: str, message: str) -> Dict[str, Any]:
        """معالجة سؤال عن التوفير"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        total = sum(e["amount"] for e in expenses)
        
        if total == 0:
            return {"response": "📭 لا توجد مصاريف للتحليل"}
        
        # تحليل الفئات
        categories = {}
        for expense in expenses:
            cat = expense["category"]
            categories[cat] = categories.get(cat, 0) + expense["amount"]
        
        # أعلى فئة
        top = max(categories.items(), key=lambda x: x[1]) if categories else None
        
        advice = "💡 نصائح للتوفير:\n\n"
        
        if top:
            category_names = {
                "food": "الأكل",
                "transport": "المواصلات",
                "bills": "الفواتير",
                "entertainment": "الترفيه",
                "shopping": "التسوق",
                "health": "الصحة",
                "education": "التعليم",
                "other": "أخرى"
            }
            cat_name = category_names.get(top[0], top[0])
            advice += f"• 🍽️ أعلى فئة إنفاق: {cat_name} ({top[1]:.2f} ج.م)\n"
            advice += f"  → حاول تقليلها بنسبة 20%\n\n"
        
        # متوسط الإنفاق اليومي
        days = (now - start_of_month).days + 1
        daily_avg = total / days
        if daily_avg > 100:
            advice += f"• 📊 متوسط إنفاقك اليومي: {daily_avg:.2f} ج.م\n"
            advice += f"  → وفر 20 ج.م يومياً = 600 ج.م شهرياً\n\n"
        
        advice += "• 💰 قاعدة 50/30/20:\n"
        advice += "  → 50% احتياجات أساسية\n"
        advice += "  → 30% رغبات\n"
        advice += "  → 20% توفير\n\n"
        
        advice += "• 🎯 حدد هدفاً للتوفير وتابعه شهرياً"
        
        return {"response": advice}
    
    @staticmethod
    async def _handle_top_category(user_id: str) -> Dict[str, Any]:
        """معالجة سؤال عن أعلى فئة"""
        
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        expenses = await Database.get_collection("expenses").find({
            "user_id": ObjectId(user_id),
            "date": {"$gte": start_of_month, "$lte": now}
        }).to_list(length=None)
        
        if not expenses:
            return {"response": "📭 لا توجد مصاريف مسجلة هذا الشهر"}
        
        categories = {}
        for expense in expenses:
            cat = expense["category"]
            categories[cat] = categories.get(cat, 0) + expense["amount"]
        
        top = max(categories.items(), key=lambda x: x[1])
        
        category_names = {
            "food": "الأكل",
            "transport": "المواصلات",
            "bills": "الفواتير",
            "entertainment": "الترفيه",
            "shopping": "التسوق",
            "health": "الصحة",
            "education": "التعليم",
            "other": "أخرى"
        }
        cat_name = category_names.get(top[0], top[0])
        total = sum(categories.values())
        percentage = (top[1] / total) * 100
        
        return {
            "response": f"🏆 أعلى فئة إنفاق هذا الشهر:\n\n"
                       f"📌 {cat_name}\n"
                       f"💰 {top[1]:.2f} ج.م\n"
                       f"📊 {percentage:.1f}% من إجمالي المصاريف"
        }