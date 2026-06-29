import os
import tempfile # для создания временной директории
import pytest # для тестов
from app import create_app # импортируем фабрику приложений

@pytest.fixture # задаем фикстуру для указывания в аргументах тестовых функций.
# pytest выполняет её перед тестом и передает результат в тест
def app():
    """Создаёт тестовое приложение с временной БД и хранилищем."""
    with tempfile.TemporaryDirectory() as tmpdir: # создаем временную папку. после выхода из with все удаляется
        test_config = { # словарь с настройками, переопределяющими стандартные из Config
            'STORAGE_DIR': os.path.join(tmpdir, 'store'), # путь внутри временной папки, чтобы файлы не сохранялись в реальную store/
            'DATABASE': os.path.join(tmpdir, 'test.db'), # временный файл test.db вместо store/file_storage.db
            'TESTING': True, # включаем режим тестирования flask
            # Пользователи для инициализации БД
            'INIT_USERS': [
                ["alice", "password1"],
                ["bob", "password2"]
            ]
        }
        app = create_app() # создаем экземпляр приложения через фабрику
        app.config.update(test_config) # применяем временные настройки поверх существующих

        with app.app_context(): # активируем контекст приложения
            from app.database import init_db
            init_db() # инициализируем временную БД

        yield app


@pytest.fixture # задаем фикстуру для указывания в аргументах тестовых функций
# pytest выполнит ее перед тестом и передаст результат в тест
def client(app):
    """Тестовый клиент для запросов."""
    return app.test_client() # с его помощью делаем запросы к приложению без реального HTTP-сервера


# следующие фикстуры возвращают готовый заголовок для Basic-авторизации
@pytest.fixture
def auth_headers():
    """Заголовок авторизации для alice (корректный)."""
    import base64
    credentials = base64.b64encode(b"alice:password1").decode('utf-8')
    return {'Authorization': f'Basic {credentials}'}

@pytest.fixture
def auth_headers_bob():
    """Заголовок авторизации для bob."""
    import base64
    credentials = base64.b64encode(b"bob:password2").decode('utf-8')
    return {'Authorization': f'Basic {credentials}'}