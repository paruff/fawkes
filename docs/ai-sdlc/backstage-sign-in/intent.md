# Intent: people can sign in to Backstage

**Traces to:** #3463, epic #3229 (AC-BETA-01), #2629 (sign-in proof before the Ingress), #2190 (SSO).

**Who:** a developer who isn't a maintainer and wants to scaffold a service from Backstage, and the approver who reviews
what they ship.

**Job:** open `https://backstage.platform.ufawkes.dev`, sign in with the same GitHub identity they use for Argo CD,
and see the catalog and the Python, Java and Node.js golden-path templates.

**Why now:** found on 2026-12-22 that nobody can. The stock image's sign-in page offers only a guest login, which
produces no identity, so every API call returns `401 Missing credentials` and the catalog looks empty. AC-BETA-01 needs
a non-maintainer to scaffold from Backstage, so it cannot pass until this works.

**Outcome:** the criteria in [`spec.md`](spec.md) pass, each with a linked run or screenshot.

## Non-goals

- Portal features beyond sign-in, the catalog and scaffolding (#1949 is after Beta).
- Changing how Argo CD or Grafana sign people in.
- A production cluster separate from `fawkes-dev-aks`.
