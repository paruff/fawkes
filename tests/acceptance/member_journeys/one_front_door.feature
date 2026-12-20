@AC-CP-01 @v0.7 @wip
Feature: A team's existing service gets one front door in Backstage (AC-CP-01)
  As a team that already has a service and its own tools
  I want to register it in Fawkes without rebuilding it
  So that one page links everything we use to run it

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario: Register a repository Fawkes did not create
    Given a repository that no Fawkes template created
    When I register it by following the registration guide in docs
    Then it appears in the Backstage catalog within 10 minutes of starting
    And nothing was installed in the team's own tools

  Scenario: The service page links the team's own tools
    Given my registered service
    When I open its Backstage page
    Then it links at least five tool categories, such as its repository, pipeline, board, image, dashboards and on-call
