import os
import sqlite3
from flask import g, current_app
from werkzeug.security import generate_password_hash

def get_db():
    if 'db' not in g:
        db_path = current_app.config['DATABASE']
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
    return g.db

def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db_path = current_app.config['DATABASE']
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    db = sqlite3.connect(db_path)

    db.execute("""
        CREATE TABLE IF NOT EXISTS files (
            hash TEXT PRIMARY KEY,
            owner TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL
        )
    """)

    # Добавить пользователей из конфига, если таблица пуста
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        init_users = current_app.config.get('INIT_USERS', [])
        for username, password in init_users:
            db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password))
            )

    db.commit()
    db.close()

# --- Функции для работы с пользователями ---
def get_user(username):
    """Возвращает словарь с данными пользователя или None."""
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    return dict(row) if row else None

# --- Функции для работы с файлами (без изменений) ---
def file_metadata_by_hash(file_hash):
    db = get_db()
    row = db.execute("SELECT hash, owner FROM files WHERE hash = ?", (file_hash,)).fetchone()
    return dict(row) if row else None

def add_file_record(file_hash, owner):
    db = get_db()
    db.execute("INSERT INTO files (hash, owner) VALUES (?, ?)", (file_hash, owner))
    db.commit()

def delete_file_record(file_hash):
    db = get_db()
    db.execute("DELETE FROM files WHERE hash = ?", (file_hash,))
    db.commit()