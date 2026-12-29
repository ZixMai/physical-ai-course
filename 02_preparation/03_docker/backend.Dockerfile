FROM python:3.12-slim
WORKDIR /app
COPY taski/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0 psycopg2-binary==2.9.10
COPY taski/backend/ .
COPY container_settings.py backend/container_settings.py
ENV DJANGO_SETTINGS_MODULE=backend.container_settings
CMD ["sh", "-ec", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && exec gunicorn backend.wsgi:application --bind 0.0.0.0:8000"]
