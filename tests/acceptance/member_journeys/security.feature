@AC-BETA-06 @v0.4 @wip
Feature: A member's service and the platform carry no known P0 security gaps (AC-BETA-06)
  As a team shipping on Fawkes
  I want secrets, images and credentials handled safely by default
  So that using the golden path does not create risk

  Scenario: Every platform secret comes from OpenBao through External Secrets
    Then every ExternalSecret on the cluster is synced
    And no platform manifest holds a CHANGE_ME placeholder

  Scenario Outline: The running image of each golden path is signed
    Then the image "<path>" runs in production is signed by the Fawkes pipeline

    Examples:
      | path               |
      | python-fawkes-path |
      | java-fawkes-path   |
      | nodejs-fawkes-path |
