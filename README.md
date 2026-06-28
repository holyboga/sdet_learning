# SDET Learning Artifacts

Учебно-практические артефакты для SDET roadmap.

## Что внутри

- `scripts/qa_summary.py` — первый Python-скрипт для подсчета результатов тестового прогона.
- `scripts/seed_test_users.py` — MVP утилиты подготовки тестовых пользователей через API.
- `tests/test_frequent_manual_scenario.py` — шаблон автотеста частого ручного сценария через API.
- `performance/critical_api_load.js` — k6 smoke load test с p95/error rate thresholds.
- `Dockerfile.tests` и `docker-compose.test.yml` — воспроизводимый тестовый runner + БД/очередь.
- `ci/gitlab-ci.example.yml` — пример CI smoke/regression pipeline с reruns и artifacts.
- `quarantine.json` и `conftest.py` — MVP flaky quarantine процесса.
- `plugins/sdet_notifier.py` — PyTest plugin для Telegram/Slack уведомлений.
- `dashboard/` — агрегация JUnit/k6/quarantine и HTML dashboard.
- `docs/RUNBOOK.md` — команды запуска и operational flow.
- `docs/ONBOARDING.md` — короткий онбординг и shift-left checklist.
- `data/users.sample.csv` — пример входных данных без реальных персональных данных.
- `tests/` — простые pytest-style проверки для учебных функций.

## Test Data Seeder

Dry-run без запросов в API:

```bash
python scripts/seed_test_users.py --input data/users.sample.csv --dry-run
```

Генерация тестовых пользователей без входного файла:

```bash
python scripts/seed_test_users.py --count 3 --email-domain example.test --dry-run
```

Реальный запуск против API:

```bash
export SDET_BASE_URL="https://dev.example.com/api"
export SDET_AUTH_TOKEN="token-value"
python scripts/seed_test_users.py \
  --input data/users.sample.csv \
  --endpoint /users/ \
  --output created-users-report.json
```

## Безопасность

- Не коммить реальные токены, пароли и персональные данные.
- Перед реальным запуском сначала используй `--dry-run`.
- Для cleanup используй отчет из `--output`: там сохраняются отправленные payload и ответы API.

## Functional Tests

```bash
python3 -m pytest tests --junitxml=reports/junit-functional.xml
```

С rerun-политикой для CI:

```bash
python3 -m pytest tests --reruns 2 --reruns-delay 1 --rerun-show-tracebacks
```

## Scenario Pack

```bash
bash scripts/run_scenario_pack.sh
```

## Docker / Compose

```bash
docker compose -f docker-compose.test.yml build test-runner
docker compose -f docker-compose.test.yml run --rm test-runner
```

## Ansible

```bash
ansible-playbook -i ansible/inventory.ini ansible/playbook.yml
```

## Notifications

```bash
export SDET_SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
python3 -m pytest tests --sdet-notify -p plugins.sdet_notifier
```

Telegram:

```bash
export SDET_TELEGRAM_BOT_TOKEN="token"
export SDET_TELEGRAM_CHAT_ID="chat-id"
python3 -m pytest tests --sdet-notify -p plugins.sdet_notifier
```

## Aggregated Dashboard

```bash
python3 dashboard/aggregate_results.py --output reports/aggregated_results.json
python3 dashboard/generate_dashboard.py --input reports/aggregated_results.json --output reports/sdet-dashboard.html
```
