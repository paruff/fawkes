Feature: Analytics Dashboards
  As a platform team member
  I want analytics dashboards built from real usage and experiment data
  So that I can understand usage trends, feature adoption and experiment results

  Each scenario stands up the dashboard service with Plausible and the experimentation service faked at their APIs.

  Scenario: The dashboard service is healthy
    When I check the dashboard service health
    Then it reports itself healthy

  Scenario: Usage trends are Plausible's numbers
    Given Plausible reports 300 visitors, 2000 page views, a 40 percent bounce rate and 120 second visits
    And Plausible reports "/catalog" as the top page with 900 views
    When I open the usage trends
    Then the dashboard shows 300 users, 2000 page views, a 40 percent bounce rate and 120 second sessions
    And "/catalog" is the top page with 900 views
    And the usage numbers are exported for Prometheus

  Scenario: An analytics outage is shown, not hidden behind invented numbers
    Given Plausible is unreachable
    When I open the usage trends
    Then the dashboard says usage data is unavailable

  Scenario: Experiment results come from the experimentation service
    Given the experimentation service lists a running experiment "New Onboarding Flow" with variants control and variant-a
    When I open the experiment results
    Then the dashboard shows "New Onboarding Flow" as running with variants control and variant-a

  Scenario: Feature adoption reflects recorded usage
    Given Plausible reports 300 visitors and no feature goals
    When I open feature adoption
    Then the dashboard shows no adopted features

  Scenario: Feature adoption is the share of users who completed each feature's goal
    Given Plausible reports 200 visitors, 50 of whom completed the "Deploy Application" goal 80 times
    When I open feature adoption
    Then "Deploy Application" is adopted by 25 percent of users with 80 uses

  Scenario: Experiment conversions come from the experiment's statistics
    Given the experimentation service lists a running experiment "New Onboarding Flow" with variants control and variant-a
    And its statistics show control converting 25 of 100 and variant-a 35 of 100, with variant-a the significant winner
    When I open the experiment results
    Then variant-a converts at 0.35 and is the significant winner
