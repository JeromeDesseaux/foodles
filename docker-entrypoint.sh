#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
while ! python -c "import socket; s = socket.create_connection(('postgres', 5432), timeout=2); s.close()" 2>/dev/null; do
    sleep 1
done
echo "PostgreSQL is ready."

echo "Running migrations..."
python manage.py migrate --noinput

if [ "${1:-}" = "gunicorn" ]; then
    echo "Collecting static files..."
    python manage.py collectstatic --noinput

    echo "Loading fixtures..."
    python manage.py loaddata fixtures/initial_warehouse.json --ignorenonexistent || true
else
    echo "Skipping collectstatic/fixtures for non-web process: ${1:-unknown}"
fi

exec "$@"
