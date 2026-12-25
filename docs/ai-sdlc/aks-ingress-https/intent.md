# Intent: HTTPS by default on the ingress controller

**Issue:** #2854. **Status:** scope approved by the owner on 2026-12-25 (in chat).

**Who.** People who sign in to the platform's UIs on AKS, and whoever adds the next Ingress.

**Job.** Any host with a certificate is served over HTTPS without its author having to remember a setting.

**Why now.** The controller runs settings meant for local development on every cluster: the HTTPS redirect and HSTS are
off. The platform's own hosts redirect only because each Ingress asks for it. #2854 was closed on 2026-12-08 with this
still true, and was reopened on 2026-12-25.

**Goals.** The redirect and HSTS are on by default. The smoke tests check this instead of expecting it to fail.

**Non-goals.** Replacing ingress-nginx (#2376), hostnames and TLS for golden-path services (#3738), a snapshot class on
AKS (#3733), and settings that differ per cluster (#3078).
