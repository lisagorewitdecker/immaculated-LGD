# Container image for immaculater: the same gunicorn web process Heroku runs
# (see Procfile). Used by docker-compose.yml together with PostgreSQL.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8000

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . .

# WhiteNoise serves the collected, hashed static files from STATIC_ROOT.
RUN python -W ignore manage.py collectstatic --noinput \
    && useradd --create-home --uid 1000 immaculater

USER immaculater

EXPOSE 8000

CMD ["sh", "-c", "exec gunicorn immaculater.wsgi --bind 0.0.0.0:${PORT} --workers ${WEB_CONCURRENCY:-2} --access-logfile -"]
