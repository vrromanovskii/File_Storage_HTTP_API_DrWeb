import os
import json

class Config:
    STORAGE_DIR = os.environ.get('STORAGE_DIR', 'store')
    DATABASE = os.environ.get('DATABASE', os.path.join(STORAGE_DIR, 'file_storage.db'))

    # Пользователи для начальной инициализации БД (JSON-строка)
    # Формат: '[["alice", "password1"], ["bob", "password2"]]'
    _init_users = os.environ.get('INIT_USERS', '[]')
    try:
        INIT_USERS = json.loads(_init_users)
    except json.JSONDecodeError:
        INIT_USERS = []