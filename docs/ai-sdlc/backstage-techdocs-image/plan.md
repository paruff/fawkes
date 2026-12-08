# Plan: a Backstage image that can build TechDocs (#1805, criterion 5)

## Context

`platform/apps/backstage/app-config.yaml` sets `techdocs.builder: local` and
`generator.runIn: local`: Backstage runs MkDocs inside its own container. The deployed
`ghcr.io/backstage/backstage:1.55.2` has no Python, so no docs site is ever built.
`runIn: docker` would need a Docker socket in the pod, and `builder: external` needs blob
storage. The owner chose a custom image (2026-12-08).

## Approach

Two PRs, because the image must exist before Backstage points at it:

1. `platform/apps/backstage/image/Dockerfile` extends the pinned upstream image with Python 3.13
   and `mkdocs-techdocs-core==2.0.0` in a venv on `PATH`, and runs as `node`.
   `.github/workflows/build-backstage-image.yml` builds it on a `backstage-image-v*` tag and
   pushes `ghcr.io/paruff/fawkes-backstage:<version>`.
2. After the first tag is pushed, `backstage-application.yaml` uses that image.

## Verification Strategy

- `pytest tests/unit/test_backstage_techdocs_image.py` failed before the files existed and passes
  after (pinned base, pinned techdocs-core, `mkdocs` on `PATH`, non-root user, tag-triggered
  build with SHA-pinned actions).
- Local `docker build --platform linux/amd64` succeeds. As `node`, the image runs
  `mkdocs build --strict` on `paruff/python-fawkes-path` and produces `index.html`.
- After PR 2 syncs: the DevEx plane's TechDocs check gets past HTTP 404. It may still report
  403, because the plane token reads only the catalog.
