# Используем официальный Python образ
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY news_generator.py .

# Railway автоматически установит переменную PORT
# Открываем порт (Railway сам определит)
EXPOSE 8080

# Запускаем приложение
CMD ["python", "news_generator.py"]