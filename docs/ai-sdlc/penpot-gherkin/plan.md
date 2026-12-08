# Plan: penpot-integration stays Gherkin, checking how Penpot is wired

KL-19, paruff/fawkes#2713, AT-E3-004. The old feature (15 scenarios, `penpot_steps.py`) checked a live cluster; Penpot
is in `platform/apps-deferred/`, so it never ran. What can be checked is the wiring in the repository, so it becomes a
config-only feature in `tests/unit/acceptance/` (run by the unit job).

Passing (8 tests): backend, frontend and exporter each listen on their port with the stated limits and health checks;
the ingress sends `/api` to the backend and `/` to the frontend over TLS; assets live under the `penpot-data` volume
mounted in the backend; the Backstage `/penpot/api` proxy targets the backend Service's port; the component mapping
covers at least 10 Penpot components and every mapped design system component exists in `design-system/src/components`;
the design-to-code guide has guidance for designers, developers, QA and troubleshooting.

Known gap, `@known-gap-2882` (security, needs approval): the Penpot Secret, with placeholder credentials, is committed in
`deployment.yaml` instead of coming from OpenBao.

Not ported: pod state, database, PVC binding, Argo CD sync and the end-to-end design flow need a cluster (deferred app);
auth flags and the exporter formats only restated config strings; the AT-E3-004 script stays as it is.

## Verification Strategy

- `8 passed, 1 xfailed`; `--runxfail` fails the gap on its own assertion.
- Red: the frontend memory limit, the assets directory, the Backstage proxy port, a mapped component's name and the
  designers heading each failed its scenario. All restored.
