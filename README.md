Hashtag Brews
=============

[![GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml)

Hashtag Brews currently provides a Django ingredient catalogue. The [MVP roadmap](PLANS.md) adds personal inventory and private recipes, with a separate Python calculation library planned after M4.

## Continuous integration

[GitHub Actions](https://github.com/talaniz/hashtagbrews/actions/workflows/tests.yml) runs on pull requests, pushes to `main` and manual dispatch. The [workflow](.github/workflows/tests.yml) runs Gitleaks, applies migrations and tests the ingredient and account apps against disposable PostgreSQL and Elasticsearch services. It does not use a developer database. It also checks the dependency lock files and exercises login, hop creation and logout in headless Chrome.

## Local tests

Use Python 3.13, Django 5.2 LTS, PostgreSQL 17, Docker Compose and Chrome. Selenium Manager can download a matching driver. Keep the existing development environment separate. The tests recreate search indexes and must only use disposable services. The Compose project binds PostgreSQL to loopback port 55432 and legacy Elasticsearch to 59200. Do not expose the search service externally.

```sh
uv venv --python 3.13 .venv-m2
uv pip sync --python .venv-m2/bin/python dev-requirements.txt
docker compose -p hb-m2 -f docker-compose.test.yml up -d --wait
export DJANGO_SETTINGS_MODULE=hashtagbrews.settings.test
export SECRET_KEY="$(openssl rand -hex 32)"
export DB_PASSWORD=hashtagbrews-test
export DB_PORT=55432 TEST_SEARCH_PORT=59200
.venv-m2/bin/python manage.py migrate --noinput
.venv-m2/bin/python manage.py test homebrewdatabase.tests accounts.tests --noinput
.venv-m2/bin/python manage.py test functional_tests.test_headless --noinput
docker compose -p hb-m2 -f docker-compose.test.yml down
```

The 25 older Firefox scenarios use Selenium 3 APIs. They remain historical coverage outside the supported browser command. The new test runs in a clean Chrome session with its own test user. Set `BROWSER_SCREENSHOT` to a writable PNG path to retain the authenticated ingredient table.

## Dependencies and data

Edit the two `.in` manifests and regenerate both locks with Python 3.13. Use `uv pip compile --upgrade --no-header requirements.in -o requirements.txt` first. Compile `dev-requirements.in` against those constraints and retain `-r requirements.txt` as the first line of the development lock. Run `pip-audit --disable-pip --no-deps -r dev-requirements.txt` against the complete pinned set.

See [migration and rollback verification](harness/tests.md#m2-verification) before moving any existing data. The older PostgreSQL 10 preview remains separate. Use the M1 checkout and its original environment to run that version. M3 will replace the isolated Elasticsearch integration.
