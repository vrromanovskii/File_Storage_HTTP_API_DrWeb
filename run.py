from dotenv import load_dotenv
load_dotenv()  # загружает переменные из .env

from app import create_app # импортируем фабрику приложений

app = create_app() # создаём экщемпляр flask-приложения

if __name__ == '__main__': # если файл запущен напрямую, а не импортирован
    app.run(debug=True, host='0.0.0.0') # запускаем веб-сервер