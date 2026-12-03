# Plan: the python skeleton's image links to its repo (#2354)

A new ghcr package is private and unlinked unless the image carries
`org.opencontainers.image.source`. The pipeline's `scan-image` (trivy) then gets UNAUTHORIZED, and
staging could not pull it either. The label links the package to the repo, so it is public with it
(owner chose public repos, #2590). No pipeline change and no new credential.

## Verification Strategy

- `tests/unit/test_skeleton_image_source_label.py`: red before, green after.
- Live: on the scratch repo, delete the private package, add the label, rerun; `scan-image` passes and the package reports `repository` set and `visibility: public`.
