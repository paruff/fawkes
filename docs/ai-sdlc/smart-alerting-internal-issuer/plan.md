# Plan: smart-alerting gets its certificate from the internal issuer

Fixes #3134, found by the platform-service smoke test (#3113, epic #1805, AC-BETA-01 and 05). The `smart-alerting`
ingress asks `letsencrypt-prod` for a certificate for `smart-alerting.fawkes.local`. Let's Encrypt refuses
`.local` names ("Domain name does not end with a valid public suffix"), so `fawkes/smart-alerting-tls` never
issued and cert-manager kept retrying. Owner decision (2026-12-15): use the internal self-signed issuer for the
`.local` host, as the least fragile option.

Change: `services/smart-alerting/k8s/ingress.yaml` annotation `cert-manager.io/cluster-issuer` goes from
`letsencrypt-prod` to `selfsigned-issuer`, the ClusterIssuer defined in `platform/networking/tls-cluster-issuer.yaml`
and Ready on `fawkes-dev-aks`. The strict `xfail` on `test_every_certificate_is_ready` is removed.

Browsers will not trust a self-signed certificate; this host is internal. A trusted certificate needs a real
host on the platform domain and is a separate change.

## Verification Strategy

- `tests/unit/test_smart_alerting_deploy.py::test_a_local_host_is_not_issued_by_a_public_acme_issuer` written red
  first (`letsencrypt-prod`), now green with the other six.
- After Argo CD syncs: `kubectl -n fawkes get certificate smart-alerting-tls` is Ready, and
  `tests/smoke/test_platform_services.py::test_every_certificate_is_ready` passes without its xfail.
  If the Certificate keeps the old issuerRef, delete only the failed `CertificateRequest`; do not touch the Secret.
