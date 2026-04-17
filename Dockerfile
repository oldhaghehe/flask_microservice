# STAGE 1: Установка зависимостей
FROM python:3.11-slim AS builder

WORKDIR /app
COPY app/requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# STAGE 2: Финальный образ
FROM python:3.11-slim

WORKDIR /app

# Копируем установленные пакеты из builder
COPY --from=builder /root/.local /root/.local
# Копируем код приложения
COPY ./app /app

# Добавляем user-specific binaries в PATH
ENV PATH=/root/.local/bin:$PATH

EXPOSE 5000

CMD ["python", "main.py"]