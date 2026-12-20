@AC-BETA-01 @v0.5 @wip
Feature: A member delivers a new service without a maintainer (AC-BETA-01)
  As a developer who is not a Fawkes maintainer
  I want to create a service from a template and ship it
  So that my team delivers without waiting on the platform team

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario: Scaffold a Python service from the Backstage template
    When I create a service from the "python-service" template in Backstage
    Then a service repository and its GitOps repository exist
    And the service appears in the Backstage catalog with me as its owner
    And a pull request asks to onboard it to staging and production

  Scenario: A push to main is built, tested, scanned, signed and given an SBOM
    Given my scaffolded service is onboarded
    When I push a change to its main branch
    Then a Tekton PipelineRun for that commit succeeds
    And the image for that commit is signed and has an SBOM attached

  Scenario: Argo CD deploys the new commit to staging
    Given the PipelineRun for my commit succeeded
    Then Argo CD syncs my service in staging to that commit
    And my service answers on its health endpoint in staging

  Scenario: Promotion to production goes through a reviewed pull request
    Given my service runs my commit in staging
    When I open a pull request that promotes it to production
    Then it cannot merge until an approver reviews it
    And after an approver merges it, production runs my commit
