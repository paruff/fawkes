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

## Why the golden-path findings are accepted

All approved by Phil Ruff (maintainer), on the date in the row. The images are Paketo Buildpacks builds.

### setuptools in pip

pip 26.3 vendors only `pkg_resources` from setuptools 70.3.0. The flaw is in setuptools' `package_index`
(`PackageIndex`), which pip does not ship. The image's own setuptools is 84.2.1 and scans clean. pip's main branch
still vendors 70.3.0, so no upstream fix date is known.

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
