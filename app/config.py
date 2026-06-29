import os
import json

class Config:
    STORAGE_DIR = os.environ.get('STORAGE_DIR', 'store') # директория для файлов
    DATABASE = os.environ.get('DATABASE', os.path.join(STORAGE_DIR, 'file_storage.db')) # путь к файлу SQLite-базы данных

    # Пользователи для начальной инициализации БД (JSON-строка)
    # Формат: '[["alice", "password1"], ["bob", "password2"]]'
    _init_users = os.environ.get('INIT_USERS', '[]')
    try:
        INIT_USERS = json.loads(_init_users) # парсит строку из переменной окружения в объект Python
    except json.JSONDecodeError: # если в строке невалидный JSON, то json.loads выбросит исключение
        INIT_USERS = [] # в случае ошибки присваиваем пустой список