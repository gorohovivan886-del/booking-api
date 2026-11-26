from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import models, schemas, auth, database

# Cвязываем зарегистрироваться и войти(связь между запросами и безопаностью auth.py)

router = APIRouter(prefix="/auth", tags=["Auth"])  # выносим эндпоинты в отдельный файл, Все ссылки будут начинаться с /auth


# Регистрация
@router.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    # Ищем, есть ли такой email. Если есть — ошибка 400
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Шифруем пароль и создаем юзера
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(email=user.email, password_hash=hashed_password)
    db.add(new_user)  # В память
    db.commit()  # В базу
    db.refresh(new_user)  # Обновляем, чтобы получить id
    return new_user


# Логин
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    # Ищем юзера по логину (в форме он называется username, но мы туда пишем email)
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    # Если нет юзера ИЛИ пароль не совпал — 401
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    # Если все ок — даем токен
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}