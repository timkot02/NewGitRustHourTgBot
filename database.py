import sqlite3
from datetime import datetime
from config import DB_PATH


def migrate_db():
    """Добавляет недостающие колонки, если их нет"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Проверяем наличие колонки total_hours
    try:
        cursor.execute('SELECT total_hours FROM users LIMIT 1')
    except sqlite3.OperationalError:
        # Если колонки нет, добавляем её
        print("Добавляю колонку total_hours...")
        cursor.execute('ALTER TABLE users ADD COLUMN total_hours INTEGER DEFAULT 0')

    # Проверяем наличие колонки last_play (на всякий случай)
    try:
        cursor.execute('SELECT last_play FROM users LIMIT 1')
    except sqlite3.OperationalError:
        print("Добавляю колонку last_play...")
        cursor.execute('ALTER TABLE users ADD COLUMN last_play TEXT')

    conn.commit()
    conn.close()
    print("Миграция базы данных завершена.")

def init_db():
    """Инициализация БД"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            plays INTEGER DEFAULT 0,
            total_hours INTEGER DEFAULT 0,
            last_play TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# migrate_db()

def add_user(user_id, username):
    """Добавить или обновить пользователя"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Используем INSERT OR REPLACE, чтобы обновить username, если он изменился
    cursor.execute('''
        INSERT OR IGNORE INTO users (user_id, username) 
        VALUES (?, ?)
    ''', (user_id, username))
    conn.commit()
    conn.close()

def get_user_stats(user_id):
    """Получить статистику пользователя"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT username, plays, total_hours, last_play FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result if result else (None, 0, 0, None)

def increment_plays(user_id):
    """Увеличить счётчик игр"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET plays = plays + 1 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def add_hours_to_user(user_id, hours):
    """Добавить часы и обновить время последней игры"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Сохраняем время через Python в формате ISO для точности
    now_str = datetime.now().isoformat()
    cursor.execute('''
        UPDATE users 
        SET total_hours = total_hours + ?, 
            last_play = ? 
        WHERE user_id = ?
    ''', (hours, now_str, user_id))
    conn.commit()
    conn.close()

#to git