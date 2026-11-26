from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from database import Base
import enum

#ну типо как данные лежат в бд

class Role(str, enum.Enum):
    client = "client"
    admin = "admin"

#Cост брони
class BookingStatus(str, enum.Enum):
    active = "active"
    cancelled = "cancelled"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), default=Role.client) #по дефолту клиент не забыть

class Restaurant(Base):
    __tablename__ = "restaurants"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(String)
    # 1 ресторан много столиков
    tables = relationship("Table", back_populates="restaurant")

class Table(Base):
    __tablename__ = "tables"
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id")) # вн ключ на ресторан
    number = Column(Integer, nullable=False)  #номер столика
    capacity = Column(Integer, nullable=False) # сколько людей влезет
    restaurant = relationship("Restaurant", back_populates="tables")
    bookings = relationship("Booking", back_populates="table")

# Бронь
class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id")) # Кто забронировал
    table_id = Column(Integer, ForeignKey("tables.id")) # Какой столик
    datetime = Column(DateTime, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.active)
    table = relationship("Table", back_populates="bookings")