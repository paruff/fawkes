@AC-BETA-03 @v0.6 @wip @release
Feature: An adopter builds Fawkes from tagged releases (AC-BETA-03)
  As an adopter with an empty Azure subscription
  I want to stand up AKS and Fawkes from versioned releases
  So that my platform is reproducible and upgradeable

  This journey creates paid cloud resources, so it runs at release time, not nightly.

  Scenario: Empty subscription to a working platform from tagged releases
    Given an empty Azure subscription
    When I follow the release runbook with the tagged Terraform modules, Helm charts and Argo CD root app
    Then AKS and the Fawkes platform are running
    And the self-serve delivery journey passes on it
