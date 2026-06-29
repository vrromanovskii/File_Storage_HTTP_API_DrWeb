# импортируем класс HTTPBasicAuth из расширения Flask-HTTPAuth
# он берёт на себя всю рутину: чтение заголовка Authorization,
# декодирование Base64, вызов нашей функции проверки, возврат 401 при необходимости
from flask_httpauth import HTTPBasicAuth
# функция для безопасной проверки пароля
# сравнивает присланный пароль с хэшем, который мы храним в БД
from werkzeug.security import check_password_hash
# импортируем нашу функцию get_user
from app.database import get_user

auth = HTTPBasicAuth() #создаём экземпляр HTTPBasicAuth

@auth.verify_password # регистрируем функцию как верификатор пароля
def verify_password(username, password):
    user = get_user(username) # вызывает нашу функцию из database.py, выполняющую SQL-запрос
    # и возвращающую словарь типа {'username': 'alice', 'password_hash': ...}
    if user is None:
        return None
    if check_password_hash(user['password_hash'], password):
        return username # если проверка прошла, возвращаем имя пользователя
    return None # если пароль не совпал, возвращаем None

@auth.error_handler # регистрируем функцию для обработки провала аутентификации
def auth_error(status):
    from flask import jsonify # импорт для создания json ответа
    return jsonify({"error": "Unauthorized", "code": status}), status