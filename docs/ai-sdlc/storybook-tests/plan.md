# Plan: design-system-storybook BDD feature becomes repo checks

KL-19, paruff/fawkes#2701. `design-system-storybook.feature` (8 scenarios) described a running Storybook. It is in
`platform/apps-deferred`, so the steps grepped `deployment.yaml` for strings and counted directories; several had empty
bodies.

Change: `tests/unit/test_design_system_storybook.py` (CI) checks that every component has a story, the Backstage catalog
lists exactly the component directories with correct per-category counts, the Design Tokens page and a11y addon are
enabled, Service port 80 reaches the port nginx listens on (and the Dockerfile exposes), the Service selects the pods,
the Ingress routes its TLS host to the Service, the catalog's Storybook link is that host, probes, and the Argo CD
Application's path and automated sync.

Found, not fixed (paruff/fawkes#2829): nginx cannot start with the Deployment's read-only root filesystem (reproduced in
Docker; strict `xfail`), and no workflow builds the image the Deployment pulls.

Not ported: pod health, ready replicas and Argo CD Healthy/Synced belong in `make test-live` once Storybook is activated.

## Verification Strategy

- 52 pass, 1 xfail. Removing a story, changing a catalog count, removing the a11y addon, changing the nginx port, the
  TLS secret, the catalog link host, and `selfHeal` each failed the matching test; restored.
