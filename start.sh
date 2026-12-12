#!/usr/bin/env bash
set -euo pipefail
python manage.py migrate --noinput
if [[ -n "${DEMO_PASSWORD:-}" ]]; then
  python manage.py dane_demo
fi
exec gunicorn core.wsgi:application --bind "0.0.0.0:${PORT:-8000}"
