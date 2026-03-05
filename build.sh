#!/usr/bin/env bash
# build.sh — Render runs this automatically during each deploy

set -o errexit   # exit immediately if any command fails

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate
