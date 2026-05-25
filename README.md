# PulseNotify

PulseNotify is a Django and DRF backend for flight price alerts.

## Run locally

1. Start Postgres and Redis.

```bash
docker compose up -d
```

If Celery starts before Redis is up, it will keep retrying the broker connection.

2. Create a `.env` file with your local settings.

```bash
DJANGO_SETTINGS_MODULE=pulse_notify.settings.local
SECRET_KEY=dev-secret-key
DB_HOST=localhost
DB_PORT=5434
DB_NAME=pulsenotify_db
DB_USER=pulsenotify_user
DB_PASSWORD=pulsenotify_password
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

3. Install dependencies and run migrations.

```bash
uv sync
uv run python manage.py migrate
```

4. Start the web app, worker, and beat scheduler in separate terminals.

```bash
uv run python manage.py runserver 127.0.0.1:8001
uv run celery -A pulse_notify worker -l info
uv run celery -A pulse_notify beat -l info
```

## API

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/alerts/`
- `GET /api/alerts/`
- `DELETE /api/alerts/<id>/`
- `GET /api/flights/price/?route=DEL-BOM`
- `GET /api/admin/summary/`

Use `postman_collection.json` to run the assignment scenarios.

## Screenshots

These are the local Postman flow screenshots for quick reference.

### Auth

<img src="./docs/screenshots/create_user.png" alt="Create user" width="420" />
<img src="./docs/screenshots/login_user.png" alt="Login user" width="420" />
<img src="./docs/screenshots/invalid_credentials.png" alt="Invalid credentials" width="420" />

### Alerts

<img src="./docs/screenshots/create_alert.png" alt="Create alert" width="420" />
<img src="./docs/screenshots/get_alerts.png" alt="Get alerts" width="420" />
<img src="./docs/screenshots/delete_alert.png" alt="Delete alert" width="420" />
<img src="./docs/screenshots/find_unknown_alert.png" alt="Missing alert" width="420" />
<img src="./docs/screenshots/invalid_alert_save_without_credentials.png" alt="Unauthorized alert create" width="420" />

### Redis and pricing

<img src="./docs/screenshots/redis_update.png" alt="Redis update" width="420" />
<img src="./docs/screenshots/get_alert_redis.png" alt="Redis-backed price" width="420" />
