# SDET Learning Onboarding

## Goal

This folder contains practical artifacts for the SDET roadmap:

- test data seeder;
- frequent scenario automation pack;
- k6 load smoke test;
- Docker/CI test stand;
- flaky quarantine process;
- aggregated report dashboard.

## First steps

```bash
cd sdet-learning
python3 scripts/qa_summary.py --passed 1 --failed 0 --blocked 0
python3 scripts/seed_test_users.py --count 1 --dry-run
python3 -m pytest tests
```

## Do not commit

- real auth tokens;
- real passwords;
- personal data;
- local `.env` files;
- generated reports unless the team explicitly wants examples.

## Shift-left checklist

- What code changed?
- What API contract changed?
- What DB state should change?
- What logs should appear?
- Is there a `correlation-id` or `trace-id`?
- Can the scenario run in CI without manual setup?
- What cleanup is required?
