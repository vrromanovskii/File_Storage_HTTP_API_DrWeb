from flask_httpauth import HTTPBasicAuth
from werkzeug.security import check_password_hash
from app.database import get_user

auth = HTTPBasicAuth()

@auth.verify_password
def verify_password(username, password):
    user = get_user(username)
    if user is None:
        return None
    if check_password_hash(user['password_hash'], password):
        return username
    return None

@auth.error_handler
def auth_error(status):
    from flask import jsonify
    return jsonify({"error": "Unauthorized", "code": status}), status