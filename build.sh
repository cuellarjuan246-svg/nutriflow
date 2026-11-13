#!/usr/bin/env bash
# Lo ejecuta Render en cada despliegue.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Categorías, productos y usuarios iniciales (no duplica si ya existen).
python manage.py seed_demo
