#!/bin/sh
set -e

echo "Waiting for PostgreSQL..."
while ! nc -z db 5432; do
  sleep 0.5
done
echo "PostgreSQL is ready."

python manage.py makemigrations accounts lotto --noinput
python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec "$@"
