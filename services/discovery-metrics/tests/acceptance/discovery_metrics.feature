Feature: Discovery Metrics
  As a platform product manager
  I want discovery activities tracked from interview to shipped feature
  So that I can measure interviews, insights, experiments and their return

  Each scenario runs the real service against an empty database.

  Scenario: The service is healthy and says whether its database is reachable
    When I check the service health
    Then it reports itself healthy as "discovery-metrics" with its database connected

  Scenario: An interview is scheduled and then completed
    When I schedule an interview with a "Backend Engineer" from "Platform Team"
    Then the interview is "scheduled"
    When I complete the interview today after 45 minutes with 3 insights
    Then the interview is "completed"
    And it counts as an interview in the last 7 days

  Scenario: An insight from an interview is validated a week after capture
    Given a completed interview
    When I capture a "Developer Experience" insight from that interview
    Then the insight is a "draft" linked to the interview
    When I validate the insight 7 days after it was captured
    Then the insight is "validated" with a time to validation of 7 days

  Scenario: An experiment tests a validated insight and records its return
    Given a validated insight
    When I plan an experiment for that insight
    Then the experiment is "planned" and linked to the insight
    When I complete the experiment as validated with a 150 percent return
    Then the experiment is "completed", validated, with a 150 percent return

  Scenario: A feature is tracked from proposal to shipment and adoption
    When I propose a feature
    Then the feature is "proposed"
    When the feature is validated 7 days and shipped 16 days after it was proposed
    Then the feature is "shipped" with 7 days to validate and 16 days to ship
    When 75.5 percent of users adopt it with a satisfaction of 4.2
    Then the exported feature adoption rate is 75.5

  Scenario: The validation rate is the share of insights validated or implemented
    Given 10 insights, of which 5 are validated and 2 implemented
    Then the validation rate is 70 percent, in the statistics and in Prometheus

  Scenario: The average experiment return covers every experiment with a return
    Given completed experiments with returns of 120, 80 and 150 percent
    Then the exported average experiment return is about 116.67 percent

  @known-gap-2867
  Scenario: Discovery velocity is calculated for a team
    When "Platform Team" records 8 insights over the 4 weeks from 2025-12-01
    Then the team's discovery velocity is 2 insights per week

  Scenario: Every dashboard panel shows a metric the service exports
    Given discovery activity has been recorded
    Then every metric on the Discovery Metrics dashboard is exported by the service
    And the dashboard refreshes every 30 seconds
