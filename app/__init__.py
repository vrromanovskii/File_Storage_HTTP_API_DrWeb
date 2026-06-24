from flask import Flask
from app.config import Config
from app.database import init_db, close_db



def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    with app.app_context():
        init_db()

    app.teardown_appcontext(close_db)

    from app.files.routes import files_bp
    app.register_blueprint(files_bp)

    @app.route('/')
    def index():
        return {'service': 'File Storage API', 'version': '1.0'}

    return app