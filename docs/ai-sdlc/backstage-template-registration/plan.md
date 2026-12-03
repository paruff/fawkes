# Plan: register the golden-path templates in the running catalog

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354, step 3. The live catalog
had no Template entities: the Application's `appConfig` registers only the two reference repos and allows
only Component and API, so the portal had nothing to scaffold from.

## Approach

Add `templates/location.yaml` as a catalog location and allow the Template and Location kinds.

## Verification Strategy

- `pytest tests/unit/test_backstage_template_registration.py`.
- After sync: the catalog API lists the `python-service` and `nodejs-service` templates (it listed none before).
