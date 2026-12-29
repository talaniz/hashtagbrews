Hashtag Brews
=============

[![GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml)

Hashtag Brews currently provides a Django ingredient catalogue. The [MVP roadmap](PLANS.md) adds personal inventory and private recipes, with a separate Python calculation library planned after M4.

## Continuous integration

[GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml) runs on pull requests, pushes to `main` and manual dispatch. The [workflow](.github/workflows/tests.yml) runs Gitleaks, applies migrations and tests the ingredient and account apps against disposable PostgreSQL and Elasticsearch services. It does not use a developer database. Browser tests remain separate until M2.

## Local Test Setup

The legacy Django 2.0 stack runs locally with Python 3.9 and requires
PostgreSQL plus Elasticsearch. Docker Desktop is the supported local service
runtime.

```sh
uv venv --python 3.9 .venv
uv pip install --python .venv/bin/python --requirement requirements.txt
docker compose -f docker-compose.test.yml up -d
```

Run the deterministic application suite with isolated local test credentials:

```sh
DJANGO_SETTINGS_MODULE=hashtagbrews.settings.test \
SECRET_KEY=local-test-secret-key \
DB_PASSWORD=hashtagbrews-test \
.venv/bin/python manage.py test homebrewdatabase.tests accounts.tests --noinput
```

The legacy Selenium functional suite additionally requires Firefox and
`geckodriver` on `PATH`:

```sh
DJANGO_SETTINGS_MODULE=hashtagbrews.settings.test \
SECRET_KEY=local-test-secret-key \
DB_PASSWORD=hashtagbrews-test \
.venv/bin/python manage.py test functional_tests --noinput
```

Stop disposable test services when finished:

```sh
docker compose -f docker-compose.test.yml down
```
