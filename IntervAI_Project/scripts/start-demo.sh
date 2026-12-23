#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
PY="${INTERVAI_PYTHON:-$ROOT/.venv/bin/python}"
if [[ ! -x "$PY" || ! -f frontend/dist/index.html ]]; then
  echo "Run bash scripts/setup-demo.sh first."
  exit 1
fi
PORT="${PORT:-8000}"
export SECRET_KEY="${SECRET_KEY:-$("$PY" -c 'import secrets; print(secrets.token_urlsafe(48))')}"
export DEMO_PASSWORD="${DEMO_PASSWORD:-$("$PY" -c 'import secrets; print(secrets.token_urlsafe(16))')}"
export INTERVAI_DEMO_MODE=True DEMO_SQLITE=True SERVE_FRONTEND=True DEBUG=False
export INTERVAI_DISABLE_NETWORK_BOOTSTRAP=True INTERVAI_OFFLINE_SEMANTIC=True
# This runner is for a temporary localhost/Codespaces demo; HTTPS is handled by
# the Codespaces forwarding edge. General production settings remain strict.
export SECURE_SSL_REDIRECT=False
export ALLOWED_HOSTS="localhost,127.0.0.1"
if [[ -n "${CODESPACE_NAME:-}" ]]; then
  HOST="${CODESPACE_NAME}-${PORT}.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  export ALLOWED_HOSTS="$ALLOWED_HOSTS,$HOST"
  export CSRF_TRUSTED_ORIGINS="https://$HOST"
fi
cd backend
"$PY" manage.py check
"$PY" manage.py migrate --noinput
"$PY" manage.py collectstatic --noinput --verbosity 0
"$PY" manage.py seed_recruiter_demo
echo
echo "Open the app on forwarded port $PORT (or http://localhost:$PORT)."
echo "Synthetic accounts: candidate@example.invalid and recruiter@example.invalid"
echo "Private session password: $DEMO_PASSWORD"
echo "Keep the password private. Use ONLY fictional data. Stop the codespace after the demo."
echo
exec "$PY" -m gunicorn config.wsgi:application --bind "0.0.0.0:$PORT" --workers 1 --threads 2 --timeout 180 --access-logfile -
