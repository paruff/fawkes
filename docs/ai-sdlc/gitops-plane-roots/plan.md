# Plan: gitops plane validator reads its root apps from Git

Traces to paruff/fawkes#2632 and #2636. `validate-plane-gitops` expected root
Applications (`platform-bootstrap`, `fawkes-app`, `fawkes-infra`) that no longer
exist; the live roots are the ApplicationSets and Application in
`platform/bootstrap/kustomization.yaml`. The validator now derives them from that file.

## Verification Strategy

- Red (observed): three "Application ... not found" failures on `fawkes-dev-aks`.
- Green: `make validate-plane-gitops` reports the four bootstrap roots present
  (`fawkes-networking`, `platform-applications`, `path-based-applications`, `golden-paths`).
- Sync/health checks are unchanged; the remaining 23/25 is two real apps, tracked
  in #2632 (stale `datahub` Application, private `scaffold-check` gitops repo).
