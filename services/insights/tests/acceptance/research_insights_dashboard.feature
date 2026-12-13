@AT-E3-001
Feature: Research Insights Dashboard
  As a product manager or researcher
  I want the research insights dashboard to show how many insights we have, how many are validated and how fast we act
  So that I can see which research areas turn into action

  Each scenario records insights in the service and checks the numbers it publishes for the dashboard.

  Scenario: Overview counts what has been recorded and published
    Given 15 draft insights and 15 insights published months ago
    And 5 insights published in the last 7 days and 15 more earlier in the last 30 days
    When the dashboard numbers are refreshed
    Then the dashboard shows 50 total insights and 35 validated insights
    And it shows 5 published in the last 7 days and 20 in the last 30 days

  Scenario: Insights are broken down by status
    Given research insights with these statuses:
      | status    | count |
      | draft     | 10    |
      | published | 35    |
      | archived  | 5     |
    When the dashboard numbers are refreshed
    Then the dashboard shows these counts by status:
      | status    | count |
      | draft     | 10    |
      | published | 35    |
      | archived  | 5     |

  Scenario: Validation rate is shown per research category
    Given 4 "User Experience" insights, 3 of them published
    And 5 "Platform Adoption" insights, 3 of them published
    When the dashboard numbers are refreshed
    Then the validation rate for "User Experience" is 75 percent
    And the validation rate for "Platform Adoption" is 60 percent

  Scenario: Time to action is the average time from recording to publishing
    Given a "Performance" insight published 100 hours after it was recorded
    And another "Performance" insight published 140 hours after it was recorded
    When the dashboard numbers are refreshed
    Then the time to action for "Performance" is 120 hours

  Scenario: The most used tag leads the tag analytics
    Given tags used this often:
      | tag               | uses |
      | platform-adoption | 20   |
      | user-feedback     | 18   |
      | security          | 12   |
    When the dashboard numbers are refreshed
    Then "platform-adoption" is the most used tag with 20 uses

  Scenario: Every dashboard section reads numbers the service publishes
    When I open the "Research Insights Dashboard"
    Then it has the sections Research Insights Overview, Insights by Status, Insights by Category, Validation Metrics, Tag Analytics and Trend Analysis
    And every research number on it is one the insights service publishes
