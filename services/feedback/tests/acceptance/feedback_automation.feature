Feature: Feedback-to-Issue Automation
  As a platform team
  I want validated feedback triaged and turned into GitHub issues automatically
  So that user feedback is promptly addressed with the right priority

  Each scenario runs the real feedback service on an empty PostgreSQL database, with GitHub and the Mattermost webhook
  faked at their APIs.

  Scenario Outline: Triage sets priority, labels and milestone from the feedback
    Given a "<type>" rated <rating> in "<category>" saying "<comment>"
    When an admin triages it
    Then it is priority "<priority>" for milestone "<milestone>"
    And the suggested labels include <labels>

    Examples:
      | type            | rating | category    | comment                                            | priority | milestone | labels                                   |
      | bug_report      | 1      | Security    | Critical security vulnerability, data loss         | P0       | Hotfix    | "bug", "security", "P0"                  |
      | feature_request | 4      | Docs        | A nice to have enhancement for the guide           | P2       | Backlog   | "enhancement", "documentation", "P2"     |
      | feedback        | 3      | Performance | Performance issues with slow loading               | P2       | Backlog   | "performance", "category:performance"    |

  Scenario: Feedback that repeats an open issue is not filed again
    Given GitHub has an open issue "Login page not working"
    And a "bug_report" rated 2 in "Auth" saying "The login page is not working properly"
    When an admin triages it
    Then it is flagged as a duplicate of "Login page not working" and no issue is recommended

  Scenario: The automation files issues for open feedback and skips duplicates
    Given GitHub has an open issue "Login page not working"
    And a "bug_report" rated 1 in "Deploy" saying "Deploys crash with an error"
    And a "feature_request" rated 4 in "Docs" saying "Add a guide for rollbacks"
    And a "bug_report" rated 2 in "Auth" saying "The login page is not working properly"
    When an admin runs the automation
    Then it reports 3 processed, 2 issues created and 1 duplicate skipped
    And 2 GitHub issues are filed and linked to their feedback, which is now "in_progress"
    And the duplicate feedback stays "open" without an issue
    And Mattermost hears about 2 new issues, 1 duplicate and a summary

  Scenario: The automation processes at most the requested number
    Given 7 open "feedback" items
    When an admin runs the automation with a limit of 5
    Then it reports 5 processed, 5 issues created and 0 duplicates skipped

  Scenario: The automation refuses to run without GitHub
    Given GitHub is not configured
    And a "bug_report" rated 1 in "Deploy" saying "Deploys crash with an error"
    When an admin runs the automation
    Then it is refused with 503 because GitHub integration is not enabled
    And no GitHub issues are filed

  Scenario: Issues are still filed with notifications switched off
    Given notifications are switched off
    And a "bug_report" rated 1 in "Deploy" saying "Deploys crash with an error"
    When an admin runs the automation
    Then 1 GitHub issues are filed and linked to their feedback, which is now "in_progress"
    And nothing is posted to Mattermost

  Scenario: Urgent feedback alerts the team as soon as it is submitted
    Given a "bug_report" rated 1 in "Deploy" saying "Urgent blocker, production is down"
    Then Mattermost is alerted to a "P0" feedback

  Scenario: Praise does not page anyone
    Given a "feedback" rated 5 in "Docs" saying "The new docs are lovely"
    Then nothing is posted to Mattermost
