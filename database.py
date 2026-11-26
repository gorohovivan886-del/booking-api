from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# тут лежит бдшка
SQLALCHEMY_DATABASE_URL = "sqlite:///./app.db"

#подключаемся к файлу бд
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Баз класс модели
Base = declarative_base()

#перед каждым запросом
def get_db():
    db = SessionLocal()
    try:
        yield db    #отдаем сессию роутеру
    finally:
        db.close()
