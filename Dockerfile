FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-client && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home rasta
COPY . .
RUN python manage.py collectstatic --noinput && mkdir -p media backups && chown rasta:rasta media backups
USER rasta
ENV DJANGO_SETTINGS_MODULE=Rasta_Web.settings.production
CMD ["gunicorn","Rasta_Web.wsgi:application","--bind","0.0.0.0:8000","--workers","3","--access-logfile","-"]
