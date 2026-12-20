@AC-CP-03 @v1.0 @wip
Feature: DORA metrics for a service built and deployed by tools Fawkes does not run (AC-CP-03)
  As a team that keeps its own CI/CD
  I want our DORA metrics on the Fawkes dashboard
  So that we measure delivery the same way as teams on the golden paths

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario: A service built and deployed outside Fawkes shows its DORA metrics
    Given my service is built and deployed by a CI/CD tool Fawkes does not run
    And that tool sends CDEvents or OpenTelemetry events to Fawkes
    When I open the DORA metrics dashboard for my service
    Then it shows deployment frequency, lead time and change failure rate
    And they come from the same recording rules as the golden paths
