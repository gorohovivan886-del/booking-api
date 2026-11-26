from database import SessionLocal, engine
import models
from auth import get_password_hash


#Заполняет базу данными



# Убедимся, что таблицы созданы
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

def seed_data():
    # Проверяем есть ли уже данные чтобы не дублировать
    if db.query(models.Restaurant).first():
        print("Данные уже есть в базе!")
        return

    # 1. Создаем админа и клиента
    admin = models.User(email="admin@test.com", password_hash=get_password_hash("admin"), role=models.Role.admin)
    client = models.User(email="client@test.com", password_hash=get_password_hash("client"), role=models.Role.client)
    db.add_all([admin, client])
    db.commit()

    # 2. Создаем ресторан
    rest = models.Restaurant(name="Пушкин", address="Москва, Тверская 1")
    db.add(rest)
    db.commit()

    # 3. Создаем столики для ресторана
    tables = [
        models.Table(restaurant_id=rest.id, number=1, capacity=2),
        models.Table(restaurant_id=rest.id, number=2, capacity=4),
        models.Table(restaurant_id=rest.id, number=3, capacity=6),
    ]
    db.add_all(tables)
    db.commit()

    print("База успешно заполнена!")
    print("Админ: admin@test.com / admin")
    print("Клиент: client@test.com / client")

if __name__ == "__main__":
    seed_data()