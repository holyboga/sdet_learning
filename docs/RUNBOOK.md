# SDET Learning Runbook

## Local smoke

```bash
python3 scripts/qa_summary.py --passed 8 --failed 1 --blocked 1
python3 scripts/seed_test_users.py --input data/users.sample.csv --dry-run --output reports/seed-dry-run-report.json
python3 -m pytest tests --junitxml=reports/junit-functional.xml
```

## Scenario pack

```bash
bash scripts/run_scenario_pack.sh
```

Required for real API run:

- `SDET_BASE_URL`
- `SDET_AUTH_TOKEN`
- `SDET_SCENARIO_ENDPOINT`
- `SDET_K6_ENDPOINT`

## Docker test stand

```bash
bash scripts/setup_env.sh
docker compose -f docker-compose.test.yml run --rm test-runner
bash scripts/cleanup_env.sh
```

## Ansible test stand

```bash
ansible-playbook -i ansible/inventory.ini ansible/playbook.yml
```

## Aggregated report

```bash
python3 dashboard/aggregate_results.py \
  --junit reports/junit-functional.xml \
  --k6 reports/k6-summary.json \
  --quarantine quarantine.json \
  --output reports/aggregated_results.json

python3 dashboard/generate_dashboard.py \
  --input reports/aggregated_results.json \
  --output reports/sdet-dashboard.html
```

## Quarantine policy

If a test fails twice in CI:

1. Add it to `quarantine.json`.
2. Include reason and ticket.
3. Keep rerun tracebacks and logs.
4. Return the test only after root cause is fixed.
