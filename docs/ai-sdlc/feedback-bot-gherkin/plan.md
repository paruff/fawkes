# Plan: feedback-bot stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2712. The old feature (14 scenarios) had no step definitions. It moves next to its service
(`services/feedback-bot/tests/acceptance/`) and runs in `service-python-tests.yml`, like the other feedback slices.

Each scenario sends the `/feedback` slash command to the real bot as Mattermost would (form fields), with the feedback
service faked at its HTTP API so the payload the bot sends is checked.

Passing: health; five plain-language examples where sentiment, category and rating are read correctly and sent with the
user's address, and the reply shows the analysis and the stored ID; the payload says it came from Mattermost and who
sent it; an outage of the feedback service gets a friendly reply and is counted; a configured token is enforced.

Known gaps, strict xfails with defect issues:

- `@known-gap-2873`: a bare `/feedback` returns 422, so the help text is unreachable.
- `@known-gap-2872`: categories match keywords inside other words ("Builds ... too slow" is UI), and "would be great to
  have" is not read as a feature request. The issue also records that the feedback service drops the bot's `metadata`.

Changed from the old feature: its examples claimed outcomes the bot does not produce (VADER reads "way too slow" as
neutral, "Security vulnerability" as mildly positive). The kept examples state what the bot really does; the wrong
categories are the pinned gaps. Not ported: the end-to-end flow through Mattermost, the database and Backstage needs a
cluster, and the bot's target `feedback-service` is deferred, so on a cluster every submission fails today.

## Verification Strategy

- `9 passed, 3 xfailed`; `--runxfail` fails all three gaps on their own assertions.
- Red: in `app/main.py` the suggested fixes (`Form("")`, whole-word " ui ") each turned a gap into a strict XPASS
  failure; raising the 5-star threshold, renaming the source, dropping the token check and re-raising on an outage each
  failed their scenarios. All restored.
