# Plan: show the nightly platform status in Backstage

## Problem

The nightly Golden Path Verification writes `docs/PLATFORM_STATUS.md` to the `platform-status` branch. Nobody
sees it unless they open that branch on GitHub. The owner asked to see the nightly results in Backstage (2026-12-21).

## Change

- `.techdocs/platform-status/mkdocs.yml`: a TechDocs site whose only page is `PLATFORM_STATUS.md`.
- The workflow's publish step copies it to the root of the `platform-status` branch with the page.
- `catalog/platform-status.yaml`: Component `platform-status`, whose `backstage.io/techdocs-ref` is
  `url:https://github.com/paruff/fawkes/tree/platform-status`. The running catalog config
  (`platform/apps/backstage/backstage-application.yaml`) does not load `catalog-info.yaml`; its only Fawkes
  location is `templates/location.yaml`, so that file lists the component as one more target. Its rules allow
  Components, so no Application change is needed. Backstage builds TechDocs locally with `mkdocs-techdocs-core`.

Next step (separate PR): the LAN smoke report, the LAN release gate and the AKS smoke tests add their own tables.
The publish step force-pushes an orphan commit, so that step first has to keep other suites' files.

## Verification Strategy

- Unit: `tests/unit/test_platform_status_page.py` checks the site, the publish step and the catalog entity.
- Live: after the next run, the branch has `mkdocs.yml`, and Backstage's Platform Status component shows the table
  in its Docs tab after the catalog refresh.
