# app/api/analysis.py

from fastapi import APIRouter, Depends, Body
from ..services.auth_service import AuthService
from ..services.ai_analysis import AIAnalysisService 
from ..services.prediction import PredictionService
from ..services.insights import InsightsService
from ..services.categorization import CategorizationService
from pydantic import BaseModel
from ..services.recommendations import RecommendationsService
from ..services.chatbot import ChatbotService

router = APIRouter(prefix="/analysis", tags=["analysis"])

# ✅ نموذج للبيانات
class CategorizeRequest(BaseModel):
    text: str

@router.get("/expenses")
async def analyze_expenses(
    user_id: str = Depends(AuthService.get_current_user)
):
    """تحليل المصاريف باستخدام الذكاء الاصطناعي"""
    return await AIAnalysisService.analyze_expenses(user_id)

@router.get("/predictions")
async def get_predictions(
    user_id: str = Depends(AuthService.get_current_user)
):
    """توقع المصاريف للشهر القادم"""
    return await PredictionService.get_expense_predictions(user_id)

@router.get("/insights")
async def get_insights(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب تحليلات الإنفاق المتقدمة"""
    return await InsightsService.get_spending_insights(user_id)

# ✅ الطريقة الصحيحة لاستقبال النص
@router.post("/categorize")
async def categorize_text(request: CategorizeRequest):
    """تصنيف النص إلى فئة"""
    print(f"🔍 Categorizing: {request.text}")
    result = await CategorizationService.categorize(request.text)
    print(f"✅ Result: {result}")
    return result
@router.get("/recommendations")
async def get_recommendations(
    user_id: str = Depends(AuthService.get_current_user)
):
    """جلب نصائح مالية ذكية"""
    return await RecommendationsService.get_recommendations(user_id)

@router.post("/chat")
async def chat(
    data: dict,
    user_id: str = Depends(AuthService.get_current_user)
):
    """المساعد المالي الذكي - معالجة رسالة المستخدم"""
    message = data.get("message", "")
    return await ChatbotService.process_message(user_id, message)