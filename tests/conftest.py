import os
import tempfile
import pytest
from app import create_app

@pytest.fixture
def app():
    """Создаёт тестовое приложение с временной БД и хранилищем."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_config = {
            'STORAGE_DIR': os.path.join(tmpdir, 'store'),
            'DATABASE': os.path.join(tmpdir, 'test.db'),
            'TESTING': True,
            # Пользователи для инициализации БД
            'INIT_USERS': [
                ["alice", "password1"],
                ["bob", "password2"]
            ]
        }
        app = create_app()
        app.config.update(test_config)

        with app.app_context():
            from app.database import init_db
            init_db()

        yield app


@pytest.fixture
def client(app):
    """Тестовый клиент для запросов."""
    return app.test_client()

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