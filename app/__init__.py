from flask import Flask
from app.config import Config # наш класс с настройками
from app.database import init_db, close_db # функции для работы с БД



def create_app():
    app = Flask(__name__) # создаем экземпляр Flask
    app.config.from_object(Config) # загружаем настройки из класса Config

    with app.app_context(): # временно делаем контекст приложения активным
        init_db() # инициализируем бд, создаем таблицы, добавляем пользователей

    app.teardown_appcontext(close_db) # после каждого запроса закрываем соединение с БД

    from app.files.routes import files_bp # импортируем blueprint с маршрутами
    app.register_blueprint(files_bp) # регистрируем его в приложении

    @app.route('/') # регистрируем функцию index как обработчик HTTP-запроса по корневому адресу /
    def index():
        return {'service': 'File Storage API', 'version': '1.0'}

    return app