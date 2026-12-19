from datetime import datetime, timedelta
from app import app
from models import db, User, Thread, Comment, Screenshot, Guide

def seed():
    with app.app_context():
        # Пересоздаём таблицы с нуля
        db.drop_all()
        db.create_all()

        # --- Пользователи ---
        admin = User(username='admin', email='admin@gghub.local', role='admin')
        admin.set_password('admin123')

        alice = User(username='Alice', email='alice@example.com')
        alice.set_password('password123')

        bob = User(username='Bob', email='bob@example.com')
        bob.set_password('password123')

        db.session.add_all([admin, alice, bob])
        db.session.commit()

        # --- Обсуждения ---
        t1 = Thread(
            title='Лучший билд для Elden Ring под мага?',
            body='Собираю мага, не могу пройти Малению. Какие заклинания и статы качать?',
            game_tag='Elden Ring',
            author_id=alice.id,
            created_at=datetime.utcnow() - timedelta(days=2)
        )
        t2 = Thread(
            title='CS2: как улучшить аим?',
            body='Играю на 10k Premier, чувствую, что аим отстаёт. Какие тренировки помогают?',
            game_tag='CS2',
            author_id=bob.id,
            created_at=datetime.utcnow() - timedelta(days=1)
        )
        db.session.add_all([t1, t2])
        db.session.commit()

        # --- Комментарии ---
        c1 = Comment(body='Качай интеллект до 80, используй Comet Azur и Rock Sling. Малению можно застанить.', author_id=admin.id, thread_id=t1.id)
        c2 = Comment(body='Aim Lab 15 минут в день + Deathmatch. И главное — не меняй чувствительность каждый день.', author_id=bob.id, thread_id=t2.id)
        db.session.add_all([c1, c2])
        db.session.commit()

        # --- Гайды ---
        g1 = Guide(
            title='Полный гайд по началу Elden Ring',
            body='1. Выбери класс...\n2. Собери 3 семени...\n3. Найди лошадь...',
            category='Прохождения',
            author_id=admin.id,
            rating_sum=14, rating_count=3,
            is_pinned=True
        )
        g2 = Guide(
            title='Настройки CS2, которые используют про',
            body='Разрешение 4:3, растянутый экран, чувствительность 800 DPI × 1.0...',
            category='Настройки',
            author_id=alice.id,
            rating_sum=8, rating_count=2
        )
        db.session.add_all([g1, g2])
        db.session.commit()

        # --- Скриншоты (заглушки без реальных файлов) ---
        s1 = Screenshot(
            filename='placeholder1.jpg',
            description='Закат в Elden Ring',
            game_tag='Elden Ring',
            author_id=alice.id,
            likes_count=12,
            views_count=45
        )
        s2 = Screenshot(
            filename='placeholder2.jpg',
            description='Эйс в CS2 на Mirage',
            game_tag='CS2',
            author_id=bob.id,
            likes_count=7,
            views_count=30
        )
        db.session.add_all([s1, s2])
        db.session.commit()

        print('База данных заполнена тестовыми данными.')
        print('Админ: admin / admin123')
        print('Пользователь: alice / password123')


if __name__ == '__main__':
    seed()