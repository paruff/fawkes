# Plan: Backstage is reachable over HTTPS (#2629)

The owner decided on 2026-12-11 that platform UIs are visible to developers, only behind HTTPS and
GitHub sign-in (#2437). Backstage had `ingress.enabled: false`. The owner approved this
`Application` change on 2026-12-16 and has stored the GitHub OAuth app and token in OpenBao.

- `platform/apps/backstage/backstage-application.yaml`: Ingress for `backstage.platform.ufawkes.dev`
  with `className: nginx`, the `letsencrypt-prod` issuer, `ssl-redirect`, and TLS secret
  `backstage-tls`. `app.baseUrl`, `backend.baseUrl` and `backend.cors.origin` use the same host,
  because GitHub sign-in redirects to `baseUrl`.
- `tests/unit/test_backstage_values.py`: `test_there_is_deliberately_no_public_ingress` asserted the
  value this issue reverses. It is replaced by two tests, one for the Ingress and one for the
  base URLs. No test was deleted or skipped.

## Do not sync yet

The image is still 1.55.2, which matches published advisories (#2375). The issue lists a patched
image and GitHub sign-in proven on AKS as prerequisites. This PR stays a draft until both are done,
so Argo CD does not publish an unpatched image.

The OAuth app's callback must be `https://backstage.platform.ufawkes.dev/api/auth/github/handler/frame`
(owner).

## Verification Strategy

```bash
uv run pytest tests/unit/test_backstage_values.py -q
helm template backstage backstage/backstage --version 2.11.0 -f <values from the Application> \
  | grep -A12 'kind: Ingress'
```

- Red first: the two new tests failed on `main` because `ingress.enabled` was `false`.
- Green: 15 passed; the rendered Ingress has the host, TLS secret, issuer and redirect annotation.
- After merge and sync (blocked on the prerequisites above): `curl -sI http://backstage.platform.ufawkes.dev`
  redirects to HTTPS, and `/api/catalog/entities` returns 401 without sign-in. Paste both on #2629.

## Pulled 2026-12-17

The first PR merged before the prerequisites above were met, and the Ingress went live on the
unpatched 1.55.2 image. The owner said "pull". This change reverts the Ingress, the base URLs and
their tests, so the Application is as it was before the merge. Re-land with a patched image (#2375)
and GitHub sign-in proven on AKS (#2190).

### Verification Strategy (the pull)

```bash
uv run pytest tests/unit/test_backstage_values.py -q   # the "no public ingress" test is back and passes
curl -s -o /dev/null -w '%{http_code}\n' https://backstage.platform.ufawkes.dev/   # after merge and sync
```

- After merge and sync, `kubectl -n fawkes get ingress backstage` reports not found and the `curl`
  no longer returns 200. Paste both on #2375.

## Re-landed 2026-12-22 (draft, owner decides when to merge)

The owner approved the sign-in Ingress again on 2026-12-22 and set the GitHub OAuth app's callback to
`https://backstage.platform.ufawkes.dev/api/auth/github/handler/frame`. The image is still 1.55.2
(#2375), so merging publishes a Backstage that matches published advisories. Argo CD applies the
Ingress as soon as this merges.

### Verification Strategy (the re-land)

```bash
uv run pytest tests/unit/test_backstage_values.py tests/unit/test_backstage_sign_in.py -q
kubectl --context fawkes-dev-aks -n fawkes get ingress backstage          # after merge and sync
curl -sI http://backstage.platform.ufawkes.dev/ | head -3                 # redirects to https
curl -s -o /dev/null -w '%{http_code}\n' https://backstage.platform.ufawkes.dev/api/catalog/entities  # 401
```

- Red first: the two HTTPS tests failed against `ingress.enabled: false`, then passed.
- `test_the_sign_in_callback_address_is_the_port_forward_until_the_ingress_lands` is renamed and now
  expects the Ingress host. No test was deleted or skipped.
- After sync, an allowed developer signs in and a GitHub user outside `catalog/org.yaml` is refused.
