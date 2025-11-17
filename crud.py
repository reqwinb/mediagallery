from sqlalchemy.orm import Session
from models import SessionLocal, MediaItem, Review
from faker import Faker
import os

fake = Faker()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_sample_data():
    db = SessionLocal()
    
    # Создаем примеры медиа-контента
    media_items = [
        MediaItem(
            title=fake.sentence(),
            description=fake.paragraph(),
            filename=f"sample_{i}.jpg",
            file_type="image"
        ) for i in range(5)
    ]
    
    # Создаем примеры документов
    media_items.extend([
        MediaItem(
            title=fake.sentence(),
            description=fake.paragraph(),
            filename=f"document_{i}.pdf",
            file_type="document"
        ) for i in range(3)
    ])
    
    # Создаем примеры рецензий
    reviews = [
        Review(
            author=fake.name(),
            content=fake.text(),
            rating=fake.random_int(min=1, max=5)
        ) for _ in range(4)
    ]
    
    db.add_all(media_items)
    db.add_all(reviews)
    db.commit()
    db.close()
    print("Примеры данных добавлены в базу!")

if __name__ == "__main__":
    create_sample_data()