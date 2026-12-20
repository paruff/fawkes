@AC-CP-05 @v0.7 @wip
Feature: A team sees its value stream from issue to production (AC-CP-05, draft)
  As a delivery team
  I want to see how work flows from an issue to production
  So that we can find and remove the slowest step

  The 0.7 milestone names AC-CP-05 (a value stream map with flow metrics) but the roadmap does not
  define it yet; these scenarios change when the criterion is written.

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario: An issue's path to production is visible
    Given an issue that was closed by a change now running in production
    When I open the value stream map for my service
    Then it shows the issue, the pull request, the pipeline run and the production deployment in order
    And it shows the time spent in each stage

  Scenario: Flow metrics are shown for the service
    When I open the value stream map for my service
    Then it shows the service's flow metrics, such as flow time and flow load
