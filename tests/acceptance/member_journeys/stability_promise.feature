@AC-1.0-01 @v1.0 @wip @release
Feature: An adopter upgrades within 1.x without breakage (AC-1.0-01)
  As an adopter who pins Fawkes releases
  I want upgrades within 1.x to keep working
  So that I can take fixes without redoing my platform

  Scenario: Upgrade from the previous minor release
    Given a platform installed from the previous minor release's pinned Terraform modules, Helm charts and Argo CD root app
    When I upgrade to the new release
    Then the upgrade runs in CI without manual steps
    And the self-serve delivery journey still passes

  Scenario: The deprecation policy is published
    When I read the deprecation policy
    Then it says how long a deprecated input keeps working within 1.x
