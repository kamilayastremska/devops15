# DeadlineFlow: від коду до працюючого сервісу

Невеликий Flask-сервіс (список завдань з дедлайнами) для практичної роботи №15 з курсу «Вступ до DevOps». Мета проєкту: показати шлях «код → збірка → перевірка → працюючий сервіс».

## Що всередині

- `app.py`: Flask-застосунок (`/`, `/health`, `/tasks`, `/metrics`), логи рівнів INFO та ERROR
- `test_app.py`: тести pytest
- `Dockerfile`: multi-stage збірка на `python:3.12-slim`
- `Dockerfile.single`: одноетапна версія, лише для порівняння розміру образу
- `docker-compose.yml`: застосунок + Prometheus + Grafana
- `.github/workflows/ci.yml`: CI у GitHub Actions (тести, збірка образу, smoke-тест, Trivy)

## Запуск однією командою

```bash
docker compose up --build
```

Після старту:

- застосунок: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (початковий логін і пароль: `admin` / `admin`)

Перевірка:

```bash
curl http://localhost:8000/
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Здати ПР15"}'
curl http://localhost:8000/tasks
```

Зупинка: `docker compose down`.

## Тести локально

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
```

## CI

Пайплайн запускається при кожному push і pull request. Кроки: встановлення залежностей (з кешем pip), `pytest`, збірка Docker-образу, smoke-тест контейнера (`curl --fail` на `/` і `/health`), сканування образу Trivy.

## Моніторинг

Застосунок віддає метрики на `/metrics` (`app_requests_total`, `app_request_duration_seconds`). Prometheus збирає їх кожні 5 секунд. У Grafana джерело даних: `http://prometheus:9090`, приклад запиту для панелі: `sum by (endpoint) (rate(app_requests_total[1m]))`.

Логи контейнера: `docker compose logs app`.

## AI Usage

- Claude (Anthropic): допомога зі структурою проєкту та початковими версіями `app.py`, тестів, Dockerfile, `docker-compose.yml`, CI-конфігу та цього README.
- Весь код запущено й перевірено мною, кожне рішення я можу пояснити.
- Інші AI-інструменти (ChatGPT, Copilot) не використовувалися.
