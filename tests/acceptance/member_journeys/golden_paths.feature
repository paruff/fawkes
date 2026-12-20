@AC-BETA-02 @v0.4 @wip
Feature: Each golden path works end to end (AC-BETA-02)
  As a developer choosing a language
  I want each golden path's reference service running in staging and production
  So that I know the path I pick will carry my service the same way

  Scenario Outline: The reference service runs in staging and production
    Then the "<path>" application is Synced and Healthy in staging and production
    And "<path>" answers on its health endpoint in staging and production

    Examples:
      | path               |
      | python-fawkes-path |
      | java-fawkes-path   |
      | nodejs-fawkes-path |

  Scenario Outline: The Backstage template creates what the reference service runs
    When I render the "<template>" template
    Then its files match the "<path>" reference repository's layout

    Examples:
      | template       | path               |
      | python-service | python-fawkes-path |
      | java-service   | java-fawkes-path   |
      | nodejs-service | nodejs-fawkes-path |
