from fastapi import FastAPI
from database import engine, Base
import models
from auth_router import router as auth_router
from bookings import router as bookings_router

# Создаем таблицы если их нет
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Restaurant Booking API", version="1.0.0") #создаем приложение

# Подключаем роутеры
app.include_router(auth_router)
app.include_router(bookings_router)

@app.get("/")     #эндпоинт для проверки
def root():
    return {"status": "ok", "docs": "/docs"}