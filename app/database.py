import os # для раобты с путями
import sqlite3 # для работы с SQLite
from flask import g, current_app # g хранит данные в течение одного запроса, используем для соединения с БД. Через current_app получаем доступ к app.config
from werkzeug.security import generate_password_hash # функция для хэширования паролей по безопасному алгоритму

def get_db(): # функция, возвращающая соединение с БД для текущего запроса
    if 'db' not in g: # проверяем, нет ли уже соединения в объекте g. Создаем
        db_path = current_app.config['DATABASE'] # берём путь к файлу БД из конфигурации приложения
        g.db = sqlite3.connect(db_path) # открываем файл SQLite и сохраняем соединение в g.db
        g.db.row_factory = sqlite3.Row # меняем способ возврата строк из БД. По умолчанию sqlite3 возвращает кортежи, к которым нужно обращаться по индексу (например, row[0]). После установки Row мы сможем обращаться к полям по именам: row['hash'], row['owner']
        g.db.execute("PRAGMA journal_mode=WAL") # включает режим журналирования WAL, позволяющий одновременно читать и писать в БД без блокировок
    return g.db # возвращаем соединение

def close_db(exception=None): # функция, которую Flask вызывает после завершения запроса
    db = g.pop('db', None) # извлекаем соединение из g и сразу удаляем его там
    if db is not None: # если соединение было токрыто
        db.close() # закрываем его


def init_db(): # инициализация базы данных при старте приложения
    db_path = current_app.config['DATABASE'] # путь к файлу БД
    os.makedirs(os.path.dirname(db_path), exist_ok=True) # создаём родительский каталог для файла БД (например, store/), если его нет. Параметр exist_ok=True не вызывает ошибку, если каталог уже существует
    db = sqlite3.connect(db_path) # открываем соединение с БД

    # создаем таблицу files с тремя полями
    db.execute("""
        CREATE TABLE IF NOT EXISTS files ( 
            hash TEXT PRIMARY KEY,
            owner TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # таблица users с полями username и password_hash
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL
        )
    """)

    # Добавить пользователей из конфига, если таблица пуста
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        init_users = current_app.config.get('INIT_USERS', []) # берем список пользователей из конфигурации
        for username, password in init_users: # проходим по парам (логин, пароль)
            db.execute( # добавляет запись в таблицу users, используя параметризованные запросы для защиты от инъекций
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password))
            )

    db.commit() # фиксируем изменения в БД
    db.close() # закрываем временное соединение

# --- Функции для работы с пользователями ---
def get_user(username): # ищет пользователя по логину
    """Возвращает словарь с данными пользователя или None."""
    db = get_db() # получаем текущее соединение
    row = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    return dict(row) if row else None # если пользователь найден, преобразуем строку в словарь, чтобы в вызывающем коде можно было писать user['password_hash']

# --- Функции для работы с файлами ---
def file_metadata_by_hash(file_hash): # ищет запись о файле по его хэшу
    db = get_db()
    # получаем строку, где хранятся хэш и владелец
    row = db.execute("SELECT hash, owner FROM files WHERE hash = ?", (file_hash,)).fetchone()
    return dict(row) if row else None # возвращаем словарь с ключами hash и owner

def add_file_record(file_hash, owner): # добавляет запись о новом файле
    db = get_db()
    # вставляем строку с параметрами
    db.execute("INSERT INTO files (hash, owner) VALUES (?, ?)", (file_hash, owner))
    db.commit() # фиксируем транзакцию

def delete_file_record(file_hash): # удаляет запись о файле
    db = get_db()
    # удаляем строку по хэшу
    db.execute("DELETE FROM files WHERE hash = ?", (file_hash,))
    db.commit() # фиксируем