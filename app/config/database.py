# app/config/database.py

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

class Database:
    client = None
    db = None

    @classmethod
    async def connect_db(cls):
        try:
            mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
            db_name = os.getenv("DATABASE_NAME", "expense_tracker")
            
            cls.client = AsyncIOMotorClient(mongodb_url)
            cls.db = cls.client[db_name]
            
            # اختبار الاتصال
            await cls.client.admin.command('ping')
            print("✅ تم الاتصال بـ MongoDB بنجاح")
        except Exception as e:
            print(f"❌ فشل الاتصال بـ MongoDB: {e}")
            raise

    @classmethod
    async def close_db(cls):
        if cls.client:
            cls.client.close()
            print("🔌 تم قطع الاتصال بـ MongoDB")

    @classmethod
    def get_collection(cls, name: str):
        return cls.db[name]