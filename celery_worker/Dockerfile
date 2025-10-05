# Используем базовый образ Python
FROM python:3.10-slim

# Устанавливаем зависимости
COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

# Копируем исходный код
COPY . /app
WORKDIR /app

# Устанавливаем переменную окружения для Celery
ENV CELERY_BROKER_URL redis://redis:6379/0
ENV CELERY_RESULT_BACKEND redis://redis:6379/0

# Запускаем Celery worker
CMD ["celery", "-A", "celery_app.celery_app", "worker", "--loglevel=info"]
