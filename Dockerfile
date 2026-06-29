# подтягиваем образ питона
FROM python:3.12-slim

# задаем рабочую директорию
WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY . .

# Настройка Flask для запуска внутри контейнера
ENV FLASK_APP=run.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV FLASK_RUN_PORT=5000

# контейнер слушает порт 5000
EXPOSE 5000

# выполняем при запуске контейнера
CMD ["python", "-m", "flask", "run"]