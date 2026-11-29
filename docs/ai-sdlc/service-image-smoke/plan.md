# Plan: start the service images, and make the check requirable

Follows #2471, whose job proved only that images build and import.

## Approach

`scripts/smoke-service-image.sh` starts each image, waits for its health
endpoint and Docker `HEALTHCHECK`, and for database services runs migrations
and a write and a read against Postgres. The workflow runs on every pull
request (building only changed services) so "Service images" can be required.

## Verification Strategy

- `pytest tests/unit/test_required_checks_always_report.py`.
- The script passes on every current image, and fails on the images from before
  today's Postgres, schema and health-check fixes.
