FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src
ENV DATABASE_PATH=/tmp/crypto_signals.sqlite3

WORKDIR /app

COPY requirements.txt pyproject.toml ./
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir -e .

COPY src ./src

EXPOSE 8000

CMD ["sh", "-c", "uvicorn crypto_signal.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
