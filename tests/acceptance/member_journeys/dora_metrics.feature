@AC-BETA-05 @v0.5 @wip
Feature: A team sees its real DORA metrics (AC-BETA-05)
  As a delivery team
  I want deployment frequency, lead time, change failure rate and time to restore for my service
  So that we improve from evidence, not guesses

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario Outline: Each golden-path service has all four DORA metrics
    When I open the DORA metrics dashboard in Grafana for "<path>"
    Then it shows deployment frequency, lead time, change failure rate and time to restore
    And each comes from Fawkes recording rules, not sample data

    Examples:
      | path               |
      | python-fawkes-path |
      | java-fawkes-path   |
      | nodejs-fawkes-path |

  Scenario: A new deployment moves deployment frequency
    Given my service was deployed to staging since the last measurement
    Then its deployment frequency counts that deployment
