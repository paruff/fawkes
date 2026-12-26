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

**Superseded 2026-12-26 (#3463):** `uFawkes/fawkes-backstage` builds, scans and signs the image, MkDocs included, so
`build-backstage-image.yml` was removed before it ever ran, with the `Dockerfile` it built and that file's tests. A test
now fails if any workflow here publishes that image.

## Verification Strategy

- `pytest tests/unit/test_backstage_techdocs_image.py` failed before the files existed and passes
  after (pinned base, pinned techdocs-core, `mkdocs` on `PATH`, non-root user, tag-triggered
  build with SHA-pinned actions).
- Local `docker build --platform linux/amd64` succeeds. As `node`, the image runs
  `mkdocs build --strict` on `paruff/python-fawkes-path` and produces `index.html`.
- After PR 2 syncs: the DevEx plane's TechDocs check gets past HTTP 404. It may still report
  403, because the plane token reads only the catalog.

## Plane token reads TechDocs (owner approved the RBAC change, 2026-12-17)

The matrix run 50067912006 left "TechDocs Viewable" PENDING on every leg: HTTP 403, because the plane
token's `accessRestrictions` named only `catalog.entity.read`. The `golden-path-plane` token now also
reaches the `techdocs` plugin (plugin-wide: TechDocs declares no permission list). No other plugin, no
write on the catalog. `tests/unit/test_backstage_plane_token.py` and `test_backstage_scaffolder_token.py`
assert the new scope; they were red first.

Not proven until it syncs: whether TechDocs forwards this restricted token to the catalog when it
resolves the entity. If the check still reads 403 after sync, the catalog scope may need to be
plugin-wide as for the scaffolder token (a wider grant, so a new owner decision). Verify with a
`golden-path-verification` run after merge.
