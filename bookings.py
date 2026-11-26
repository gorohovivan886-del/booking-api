from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import models, schemas, auth, database


#сердце проекта(логика)
router = APIRouter(prefix="/bookings", tags=["Bookings"])


# Создание брони
@router.post("/", response_model=schemas.BookingResponse)
def create_booking(
        booking: schemas.BookingCreate,  #принимает json
        db: Session = Depends(database.get_db),
        current_user: models.User = Depends(auth.get_current_user)  # Ес токена нет пошел отсюда вон
):
    # 1. Проверяем есть ли такой столик по id
    table = db.query(models.Table).filter(models.Table.id == booking.table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")

    # 2. Проверка на нельзя бронировать вчерашний день
    if booking.datetime < datetime.now():
        raise HTTPException(status_code=400, detail="Cannot book in the past")

    # 3. ГГЛАВНЫЙ БИЗНЕС ЛОГИК СВЕРЯЮ КОРОЧЕ ПО ВСЕМ ПАРАМТЕРАМ ЕСЛИ СОВПАДАЕТ ЗНАЧИТ ЕМАЕ УЖЕ ЕСТЬ ТАКОЙ СТОЛИК НЕ СОЗДАТЬ ДУБЛИКАТ
    existing_booking = db.query(models.Booking).filter(
        models.Booking.table_id == booking.table_id,
        models.Booking.datetime == booking.datetime,
        models.Booking.status == models.BookingStatus.active
    ).first()

    # Если нашли дубль значит столик занят ошибка 400(
    if existing_booking:
        raise HTTPException(status_code=400, detail="This table is already booked for this time")

    # 4. Вск проверки пройдены значит создаем бронь
    new_booking = models.Booking(
        user_id=current_user.id,  # Берем id из токена, а не из запроса! (безопасность)
        table_id=booking.table_id,
        datetime=booking.datetime
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    return new_booking


# Получить МОИ брони
@router.get("/my", response_model=list[schemas.BookingResponse])
def get_my_bookings(
        db: Session = Depends(database.get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    # Ищем только те брони, где user_id совпадает с тем, кто прислал токен
    return db.query(models.Booking).filter(models.Booking.user_id == current_user.id).all()