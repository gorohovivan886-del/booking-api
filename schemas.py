from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from models import Role, BookingStatus

#как эти данные(в моделях) уже по инету летают(json к примеру)

class UserCreate(BaseModel):
    email: EmailStr
    password: str

# Ответ, отдаем клиенту(пароль наружу нини)
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: Role
    class Config:
        from_attributes = True # прям из базы берем данные


class BookingCreate(BaseModel):
    table_id: int
    datetime: datetime

# Для ответа о брони
class BookingResponse(BaseModel):
    id: int
    user_id: int
    table_id: int
    datetime: datetime
    status: BookingStatus
    class Config:
        from_attributes = True