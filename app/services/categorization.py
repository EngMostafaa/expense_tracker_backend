# app/services/categorization.py

import re
from typing import Dict, Any

class CategorizationService:
    
    # ✅ قاعدة بيانات الكلمات المفتاحية
    KEYWORDS = {
        "food": [
            "مطعم", "اكل", "غذاء", "وجبة", "برجر", "بيتزا", "ساندويتش",
            "mcdonald", "kfc", "burger", "pizza", "restaurant", "food",
            "cafe", "coffee", "شاورما", "فول", "فلافل"
        ],
        "transport": [
            "مواصلات", "تاكسي", "أجرة", "بنزين", "سولار", "قطار", "مترو",
            "bus", "taxi", "uber", "careem", "fuel", "gas", "petrol",
            "تيك توك", "اوبر"
        ],
        "bills": [
            "فواتير", "كهرباء", "ماء", "غاز", "نت", "انترنت", "تليفون",
            "electricity", "water", "gas", "internet", "phone", "bill"
        ],
        "entertainment": [
            "ترفيه", "سينما", "مسرح", "حفلة", "نادي", "جيم", "رياضة",
            "cinema", "movie", "theater", "club", "gym", "sport"
        ],
        "shopping": [
            "تسوق", "ملابس", "أحذية", "شنط", "اكسسوارات", "مول",
            "shopping", "clothes", "shoes", "mall", "store", "buy"
        ],
        "health": [
            "صحة", "دكتور", "مستشفى", "صيدلية", "دواء", "علاج",
            "doctor", "hospital", "pharmacy", "medicine", "health"
        ],
        "education": [
            "تعليم", "مدرسة", "جامعة", "كورس", "كتاب", "دراسة",
            "school", "university", "course", "book", "education"
        ]
    }
    
    @staticmethod
    async def categorize(text: str) -> Dict[str, Any]:
        """تصنيف النص إلى فئة"""
        
        text_lower = text.lower().strip()
        
        # البحث عن تطابق
        scores = {}
        for category, keywords in CategorizationService.KEYWORDS.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            if score > 0:
                scores[category] = score
        
        # أعلى فئة
        if scores:
            best_category = max(scores, key=scores.get)
            return {
                "category": best_category,
                "confidence": min(scores[best_category] / 3, 1.0),
                "scores": scores
            }
        
        # لو مفيش تطابق → other
        return {
            "category": "other",
            "confidence": 0.0,
            "scores": {}
        }