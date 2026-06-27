# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .api import auth, expenses, budget 
from .config.database import Database
from .api import auth, expenses
from .api import auth, expenses, budget, analysis
from .api import recurring
from apscheduler.schedulers.background import BackgroundScheduler
from .services.recurring_service import RecurringService
from .api import goals

@asynccontextmanager
async def lifespan(app: FastAPI):
    """إدارة دورة حياة التطبيق"""
    # بدء التشغيل - الاتصال بقاعدة البيانات
    await Database.connect_db()
    yield
    # الإغلاق - قطع الاتصال
    await Database.close_db()

# إنشاء التطبيق
app = FastAPI(
    title="Smart Expense Tracker API",
    description="API لتتبع المصاريف مع تحليلات ذكية",
    version="1.0.0",
    lifespan=lifespan
)
# جدولة تنفيذ المصروفات المتكررة كل يوم
scheduler = BackgroundScheduler()
scheduler.add_job(
    RecurringService.execute_due_expenses,
    'interval',
    hours=24,
    id='recurring_expenses'
)
scheduler.start()

# إعداد CORS (للسماح بالاتصال من Flutter)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # في الإنتاج حدد الدومين الحقيقي
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تسجيل الروترات
app.include_router(auth.router)
app.include_router(expenses.router)
app.include_router(budget.router)
app.include_router(analysis.router)
app.include_router(recurring.router)
app.include_router(goals.router)

@app.get("/")
async def root():
    return {
        "message": "🚀 Smart Expense Tracker API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}