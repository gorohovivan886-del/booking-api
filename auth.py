from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import models, database


#безопасность

SECRET_KEY = "super_secret_key_for_study_project"  #Для шифровки токена
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")  # Шифровальщик паролей
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")  #клиент нажал замочек отправялем его регаться на /auth/login



def get_password_hash(password):
    return pwd_context.hash(password)


# проверка пароля
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# Создание токена
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# Достаем юзера из токена
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    # Если токен левый или просрочен — выдаем 401 Не авторизован тип
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    return user


# Проверка на админа если роль не админ — 403 Доступ запрещен
def get_current_admin(current_user: models.User = Depends(get_current_user)):
    if current_user.role != models.Role.admin:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return current_user