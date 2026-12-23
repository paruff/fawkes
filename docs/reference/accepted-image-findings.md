---
title: Accepted image findings
description: Every high or critical image finding the owner has accepted, read by scripts/aks-image-findings.sh
---

# Accepted image findings

Every high or critical image finding that the owner has accepted (AC-BETA-06, goal #3054, option C chosen
2026-12-15). This is the only list: `scripts/aks-image-findings.sh` reads it, and `SECURITY.md` links here. Each
row is one finding.

- An accepted finding is still printed by the script, marked `accepted until <review by>`. It does not fail
  the run until its review date has passed; after that it is marked `acceptance expired` and fails.
- Re-check each row by its review date. Move the date only with a new owner acceptance, recorded as a dated
  comment on the issue the row links. When a newer image removes the finding, bump the image and delete the row.
- An image with a tag matches exactly as the pod runs it (`docker.io/` and `library/` are ignored), so a new
  tag needs a new row.
- An image with no tag covers every build of it. The golden-path images need this, because each build has a new
  tag. Such a row must name the package version (`tar@7.5.22`), so another version is a new finding.
- A row the run did not see is reported, not silently dropped.
- The golden path's own scan runs in a pod that can't read this file, so `scan-image` in
  `platform/apps/tekton/golden-path-pipeline.yaml` carries the golden-path rows as a Trivy ignore list. A unit test
  fails if the two differ. Trivy stops accepting a finding on the review date itself, the script the day after.
- Nowhere else use `.trivyignore`, and never a severity filter: those hide a finding instead of dating it.

| Image | Finding | Package | Accepted | Review by | Why |
| --- | --- | --- | --- | --- | --- |
| `docker.io/alpine/git:v2.56.1` | CVE-2026-119586 | sqlite-libs | 2026-12-23 | 2027-01-31 | First accepted 2026-12-17, renewed 2026-12-23. The steps that use the image never call `sqlite3` (#3054, #3116). The tag was rebuilt on 2026-12-20 without the finding; a node can still hold the older build |
| `docker.io/alpine/git:v2.56.1` | CVE-2026-124747 | busybox | 2026-12-23 | 2027-01-31 | Needs `wget` to resume an FTP download; no step that uses the image runs `wget` (#3054). Fixed in 1.38.0-r12, not in the image yet |
| `docker.io/alpine/git:v2.56.1` | CVE-2026-124747 | busybox-binsh | 2026-12-23 | 2027-01-31 | Needs `wget` to resume an FTP download; no step that uses the image runs `wget` (#3054). Fixed in 1.38.0-r12, not in the image yet |
| `docker.io/alpine/git:v2.56.1` | CVE-2026-124747 | ssl_client | 2026-12-23 | 2027-01-31 | Needs `wget` to resume an FTP download; no step that uses the image runs `wget` (#3054). Fixed in 1.38.0-r12, not in the image yet |
| `ghcr.io/paruff/python-fawkes-path` | CVE-2025-47273 | setuptools@70.3.0 | 2026-12-18 | 2027-03-31 | [pip's vendored setuptools](#setuptools-in-pip) (#3220) |
| `ghcr.io/paruff/beta-check-fawkes-path` | CVE-2025-47273 | setuptools@70.3.0 | 2026-12-23 | 2027-03-31 | [pip's vendored setuptools](#setuptools-in-pip) (#3124) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140118 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140119 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140229 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140230 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140231 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140234 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140235 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140236 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140238 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140239 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140240 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140241 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140242 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140244 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140245 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140246 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140247 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140248 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140249 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140250 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140251 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-140252 | tar@7.5.22 | 2026-12-18 | 2027-01-31 | [npm's bundled tar](#tar-in-npm) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-97044 | golang.org/x/net@v0.63.0 | 2026-12-18 | 2027-01-31 | [Paketo's start-up helpers](#xnet-in-the-paketo-helpers) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-97047 | golang.org/x/net@v0.63.0 | 2026-12-18 | 2027-01-31 | [Paketo's start-up helpers](#xnet-in-the-paketo-helpers) (#3220) |
| `ghcr.io/paruff/nodejs-fawkes-path` | CVE-2026-127109 | promzard@3.0.1 | 2026-12-23 | 2027-01-31 | [npm's bundled promzard](#promzard-in-npm) (#3228) |
| `ghcr.io/paruff/nodejs-fawkes-path` | GHSA-8r27-mm5g-38ww | github.com/blakesmith/ar@v0.0.0-20190502131153-809d4375e1fb | 2026-12-23 | 2027-01-31 | [Paketo's start-up helper](#ar-in-the-paketo-helper) (#3228) |
| `ghcr.io/paruff/java-fawkes-path` | CVE-2026-97044 | golang.org/x/net@v0.63.0 | 2026-12-18 | 2027-01-31 | [Paketo's start-up helpers](#xnet-in-the-paketo-helpers) (#3220) |
| `ghcr.io/paruff/java-fawkes-path` | CVE-2026-97047 | golang.org/x/net@v0.63.0 | 2026-12-18 | 2027-01-31 | [Paketo's start-up helpers](#xnet-in-the-paketo-helpers) (#3220) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-139281 | linux-libc-dev@6.12.107-1 | 2026-12-23 | 2027-01-31 | [kernel headers](#kernel-headers-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-143060 | linux-libc-dev@6.12.107-1 | 2026-12-23 | 2027-01-31 | [kernel headers](#kernel-headers-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-98432 | linux-libc-dev@6.12.107-1 | 2026-12-23 | 2027-01-31 | [kernel headers](#kernel-headers-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-99083 | linux-libc-dev@6.12.107-1 | 2026-12-23 | 2027-01-31 | [kernel headers](#kernel-headers-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-99362 | linux-libc-dev@6.12.107-1 | 2026-12-23 | 2027-01-31 | [kernel headers](#kernel-headers-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-137199 | cross-spawn@7.0.6 | 2026-12-23 | 2027-01-31 | [Windows only](#cross-spawn-and-tar-in-backstage) (#3126) |
| `ghcr.io/backstage/backstage:1.55.2` | CVE-2026-59873 | tar@6.2.1 | 2026-12-23 | 2027-01-31 | [npm install tools; two copies](#cross-spawn-and-tar-in-backstage) (#3126) |
| `registry.k8s.io/ingress-nginx/controller:v1.15.1@sha256:594ceea76b01c592858f803f9ff4d2cb40542cae2060410b2c95f75907d659e1` | CVE-2026-31789 | libcrypto3@3.5.5-r0 | 2026-12-23 | 2027-01-31 | [32-bit systems only](#openssl-and-brotli-in-ingress-nginx) (#3118) |
| `registry.k8s.io/ingress-nginx/controller:v1.15.1@sha256:594ceea76b01c592858f803f9ff4d2cb40542cae2060410b2c95f75907d659e1` | CVE-2026-31789 | libssl3@3.5.5-r0 | 2026-12-23 | 2027-01-31 | [32-bit systems only](#openssl-and-brotli-in-ingress-nginx) (#3118) |
| `registry.k8s.io/ingress-nginx/controller:v1.15.1@sha256:594ceea76b01c592858f803f9ff4d2cb40542cae2060410b2c95f75907d659e1` | CVE-2026-31789 | openssl@3.5.5-r0 | 2026-12-23 | 2027-01-31 | [32-bit systems only](#openssl-and-brotli-in-ingress-nginx) (#3118) |
| `registry.k8s.io/ingress-nginx/controller:v1.15.1@sha256:594ceea76b01c592858f803f9ff4d2cb40542cae2060410b2c95f75907d659e1` | CVE-2026-111497 | brotli-libs@1.2.0-r0 | 2026-12-23 | 2027-01-31 | [no loaded module uses the decoder](#openssl-and-brotli-in-ingress-nginx) (#3118) |
| `quay.io/argoproj/argocd:v3.6.6` | CVE-2026-37236 | github.com/grpc-ecosystem/grpc-gateway@v1.16.0 | 2026-12-23 | 2027-01-31 | [the request it needs is refused](#grpc-gateway-in-argo-cd-and-argo-rollouts) (#3119) |
| `quay.io/argoproj/argo-rollouts:v1.11.0` | CVE-2026-37236 | github.com/grpc-ecosystem/grpc-gateway@v1.16.0 | 2026-12-23 | 2027-01-31 | [the flawed code is not in the program](#grpc-gateway-in-argo-cd-and-argo-rollouts) (#3119) |
| `ghcr.io/tektoncd/pipeline/resolvers-ff86b24f130c42b88983d3c13993056d:v1.18.0@sha256:206dec94a4de1675cd24461e482b56c322b28d4198c008e43814653c7123d68c` | CVE-2026-111497 | brotli-libs@1.2.0-r1 | 2026-12-23 | 2027-01-31 | [no pipeline fetches from a remote](#brotli-in-the-tekton-resolvers) (#3122) |
| `ghcr.io/cloudnative-pg/postgresql:18.7-standard-trixie` | CVE-2026-6653 | libxml2@2.12.7+dfsg+really2.9.14-2.1+deb13u3 | 2026-12-23 | 2027-01-31 | [internal database, no XML use](#libxml2-in-postgresql) (#3123) |

## Why the golden-path findings are accepted

All approved by Phil Ruff (maintainer), on the date in the row. The images are Paketo Buildpacks builds.

### setuptools in pip

pip 26.3 vendors only `pkg_resources` from setuptools 70.3.0. The flaw is in setuptools' `package_index`
(`PackageIndex`), which pip does not ship. The image's own setuptools is 84.2.1 and scans clean. pip's main branch
still vendors 70.3.0, so no upstream fix date is known.

`beta-check-fawkes-path`, the test service, has the identical Python layer and pip copy (checked in the `a1bcdd5` image
on 2026-12-23), so the same reason holds.

### tar in npm

tar 7.5.22 is bundled inside the npm that ships with Node.js 24 (Paketo node-engine 9.0.0 layer, builder 0.0.249).
The image starts the app through Paketo npm-start's start script, from package.json's `node src/index.js`, so npm,
and the tar inside it, runs only at build time. Fixed in tar 7.5.24 and 8.0.0; needs a Node.js release whose npm
bundles the fix, in a later Paketo builder.

### x/net in the Paketo helpers

golang.org/x/net v0.63.0 is in Paketo npm-install 2.4.1's `exec.d/0-setup-symlinks` helper and Paketo jvm-vendors
1.3.0's `helper`. Both run at container start, the Node.js one to link `node_modules` and the Java one to set up the
JVM; the flaws are in HTTP request handling. The Java image was scanned on 2026-12-19 and had no other high or
critical finding. Fixed in x/net 0.64.0; needs a later npm-install buildpack in a Paketo builder. Builder 0.0.249
was the newest on 2026-12-18.

### promzard in npm

promzard 3.0.1 is bundled inside npm 11.21.3. The flaw needs an attacker to control property names passed to it. In
npm only `npm init` loads it (`lib/commands/init.js`, through `init-package-json`). The image starts the app with
`node src/index.js`, and the build never runs `npm init`. No fixed version on 2026-12-23.

### ar in the Paketo helper

Paketo npm-install 2.4.1's `exec.d/0-setup-symlinks` helper lists `github.com/blakesmith/ar` as a dependency, through
syft. The flaw is a crash when reading a crafted archive. The helper only reads `package-lock.json` and makes links.
Built from the v2.4.1 source on 2026-12-23, the binary contains no function from the library. No fixed version.

## Why the third-party findings are accepted

Accepted by Phil Ruff (maintainer) on 2026-12-23, until 2027-01-31: 16 critical findings in images we don't build. The
table has 15 rows, because one covers both copies of tar in Backstage. No newer image cleared any of them on that date.
Each reason describes `fawkes-dev-aks` on 2026-12-23. If a condition below stops being true, the acceptance no longer
holds, whatever its date.

### Kernel headers in Backstage

`linux-libc-dev` holds header files for compiling C code. A container uses the node's kernel, not this package, so the
kernel flaws can't be reached through it. Goes away with our own Backstage image (#3463).

### cross-spawn and tar in Backstage

The cross-spawn flaw is in how it runs Windows batch files; the image is Linux. The two flagged copies of tar belong to
`cacache` and `node-gyp`, which npm uses to install and compile packages. The pod only runs `node packages/backend`, so
they should not run; this is read from the file layout, not traced in a running pod. The flaw is a denial of service
when unpacking a crafted archive.

### OpenSSL and Brotli in ingress-nginx

The OpenSSL flaw affects 32-bit systems only; every node is 64-bit (amd64).

The Brotli flaw is in the decoder. In this image only libcurl loads the decoder, and only the ModSecurity and
OpenTelemetry modules load libcurl. The live `nginx.conf` loads no modules. **Condition: ModSecurity and OpenTelemetry
stay off in ingress-nginx.** The project is archived, so no fixed image will come; #2376 replaces it.

### grpc-gateway in Argo CD and Argo Rollouts

The flaw lets a form-encoded POST change its own HTTP method, to get past a proxy that filters by method. Our ingress has
no such rule, and the live Argo CD server answers that request with 415. The Argo Rollouts controller contains neither the
flawed function nor the header name it reads. Version 1 of the library has no fix.

### Brotli in the Tekton resolvers

The Git resolver runs `git`, which decodes Brotli through libcurl, so a hostile Git server could reach the flaw. No
manifest in this repo and no pipeline on the cluster uses a remote resolver. **Condition: no pipeline uses the Git
resolver with a server we don't trust.** Tekton v1.18.1 and v1.19.0 still have the finding.

### libxml2 in PostgreSQL

The flaw is a crash while parsing crafted XML. The database is reachable only inside the cluster, and none of our services
or SQL uses PostgreSQL's XML functions. Debian has no fix yet.
