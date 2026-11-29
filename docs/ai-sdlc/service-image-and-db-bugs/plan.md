# Plan: service images that build and use their database

Found while testing the services against Postgres.

## Approach

Fix what stops each image building, starting, migrating or reporting health,
and answer a database rejection with a 4xx instead of a 500.

## Verification Strategy

- `pytest tests/unit/test_service_images_and_db.py` and each service's tests.
- Each affected image built and run on amd64, with Postgres 18 where it has a
  database; `alembic upgrade head` for insights and vsm.
