# File Storage HTTP API

Сервис для загрузки, скачивания и удаления файлов с HTTP API и Basic-аутентификацией.  
Файлы сохраняются на диск в структуру каталогов на основе SHA-256 хэша, метаданные — в SQLite.

## Стек

- Python 3.12
- Flask + Flask-HTTPAuth
- SQLite (легко заменить на PostgreSQL)
- Docker / docker-compose
- pytest

## Требования

- Python 3.10+ (для локального запуска)
- Docker + docker-compose (для контейнерного запуска)
- Утилита `curl` или аналог для ручного тестирования

## Установка и запуск

### Локально (без Docker)

```bash
git clone <repo-url>
cd PythonProject_DrWeb

# Виртуальное окружение
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# Зависимости
pip install -r requirements.txt

# Создайте файл .env (пример ниже)
cp .env.example .env
# Отредактируйте .env при необходимости

# Запуск
python run.py
```

Сервис будет доступен по адресу http://127.0.0.1:5000.

Через Docker
```bash
# Создайте .env (как в примере) или оставьте .env.example как основу
cp .env.example .env

# Сборка и запуск
docker-compose up --build -d
```

Сервис запустится на http://localhost:5000.
Папка store/ и база данных внутри неё сохраняются на хосте.

Конфигурация.
Все параметры передаются через переменные окружения.
Для удобства при локальном запуске используется файл .env (загружается через python-dotenv).
Docker подхватывает его автоматически, если указан env_file в docker-compose.yml.


Пример .env (скопируйте из .env.example):

```bash
env
INIT_USERS='[["alice", "password1"], ["bob", "password2"]]'
```
Если переменная пуста или отсутствует, таблица пользователей останется пустой — никто не сможет авторизоваться.

Важно: файл .env добавлен в .gitignore и не должен попадать в репозиторий.

Аутентификация
Используется Basic Auth.
Учётные данные задаются через переменную INIT_USERS при инициализации БД.
Пароли хранятся только в виде хэшей (scrypt).

Пример пользователей из .env.example:


API
Все эндпоинты, кроме скачивания, требуют авторизации.

Загрузка файла
```bash
http
POST /files/upload
Authorization: Basic <base64>
Content-Type: multipart/form-data; file=@<путь>
```
Успешный ответ (201):
```bash
json
{
  "hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```
Возможные ошибки:

400 – файл не передан или пустое имя

401 – неавторизован

409 – файл с таким хэшем уже существует

Скачивание файла
```bash
http
GET /files/<hash>
```
Успешный ответ (200): бинарное содержимое файла.
Ошибка: 404 – файл не найден.

Удаление файла
```bash
http
DELETE /files/<hash>
Authorization: Basic <base64>
```
Успешный ответ (200):
```bash
json
{
  "message": "File deleted"
}
```
Ошибки:

401 – неавторизован

403 – пользователь не является владельцем

404 – файл не найден

Примеры запросов (curl)
```bash
# 1. Создаём тестовый файл
echo "Hello, File Storage!" > test.txt

# 2. Загружаем (от имени alice)
curl -X POST -u alice:password1 -F "file=@test.txt" http://localhost:5000/files/upload

# Ответ содержит хэш, например:
# {"hash":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}

# 3. Скачиваем (хэш подставить из ответа)
curl -O -J http://localhost:5000/files/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

# 4. Пытаемся удалить чужим пользователем (bob) – ожидаем 403
curl -X DELETE -u bob:password2 http://localhost:5000/files/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

# 5. Удаляем владельцем (alice) – успех
curl -X DELETE -u alice:password1 http://localhost:5000/files/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

# 6. Проверяем, что файл удалён (404)
curl http://localhost:5000/files/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

Тестирование
```bash
pytest tests/ -v
```
Тесты покрывают:

загрузку с авторизацией и без

скачивание

удаление владельцем

удаление чужим пользователем (запрет)

дубликаты файлов

скачивание несуществующего файла

Для каждого теста создаётся временная БД и временная папка store — основные данные не затрагиваются.

Структура проекта
```bash
text
.
├── app/                     # Исходный код приложения
│   ├── __init__.py          # Фабрика create_app()
│   ├── config.py            # Конфигурация (чтение переменных)
│   ├── database.py          # Работа с SQLite
│   ├── auth.py              # Basic-авторизация
│   ├── utils.py             # Хэширование, пути к файлам
│   └── files/               # Blueprint /files/*
│       ├── __init__.py
│       └── routes.py        # Маршруты upload, download, delete
├── tests/                   # Тесты pytest
│   ├── conftest.py          # Фикстуры
│   └── test_files.py        # Тесты API
├── run.py                   # Точка входа
├── requirements.txt         # Python-зависимости
├── Dockerfile
├── docker-compose.yml
├── .env.example             # Пример файла с переменными окружения
├── .gitignore
└── README.md
```