FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SQLITE_PATH=/data/orders.sqlite3

WORKDIR /app
COPY bot ./bot
RUN mkdir -p /data && useradd --system --uid 10001 botuser \
    && chown -R botuser:botuser /app /data

USER botuser
VOLUME ["/data"]
CMD ["python", "-m", "bot"]
