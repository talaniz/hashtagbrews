Hashtag Brews
=============

[![GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml)

Hashtag Brews currently provides a Django ingredient catalogue. The [MVP roadmap](PLANS.md) adds personal inventory and private recipes, with a separate Python calculation library planned after M4.

## Continuous integration

[GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml) runs on pull requests, pushes to `main` and manual dispatch. The [workflow](.github/workflows/tests.yml) runs Gitleaks, applies migrations and tests the ingredient and account apps against disposable PostgreSQL services. It does not use a developer database. It also checks the dependency lock files and exercises login, hop creation, search and logout in headless Chrome.

## Local tests

Use Python 3.13, Django 5.2 LTS, PostgreSQL 17, Docker Compose and Chrome. Selenium Manager can download a matching driver. Keep the existing development environment separate. The Compose project binds PostgreSQL to loopback port 55432.

```sh
uv venv --python 3.13 .venv-m3
uv pip sync --python .venv-m3/bin/python dev-requirements.txt
docker compose -p hb-m3 -f docker-compose.test.yml up -d --wait
export DJANGO_SETTINGS_MODULE=hashtagbrews.settings.test
export SECRET_KEY="$(openssl rand -hex 32)"
export DB_PASSWORD=hashtagbrews-test
export DB_PORT=55432
.venv-m3/bin/python manage.py migrate --noinput
.venv-m3/bin/python manage.py test homebrewdatabase.tests accounts.tests --noinput
.venv-m3/bin/python manage.py test functional_tests.test_headless --noinput
docker compose -p hb-m3 -f docker-compose.test.yml down
```

The 25 older Firefox scenarios use Selenium 3 APIs. They remain historical coverage outside the supported browser command. The new test runs in a clean Chrome session with its own test user. Set `BROWSER_SCREENSHOT` to a writable PNG path to retain the authenticated ingredient table.

## Dependencies and data

Edit the two `.in` manifests and regenerate both locks with Python 3.13. Use `uv pip compile --upgrade --no-header requirements.in -o requirements.txt` first. Compile `dev-requirements.in` against those constraints and retain `-r requirements.txt` as the first line of the development lock. Run `pip-audit --disable-pip --no-deps -r dev-requirements.txt` against the complete pinned set.

See [migration and rollback verification](harness/tests.md#m2-verification) before moving any existing data. The older PostgreSQL 10 preview remains separate. Use the M1 checkout and its original environment to run that version. See [search parity and rollback](harness/tests.md#m3-verification).
