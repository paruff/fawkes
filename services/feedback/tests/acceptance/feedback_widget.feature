Feature: Feedback Widget in Backstage
  As a platform user
  I want to submit feedback from within Backstage
  So that I can provide input on the platform experience

  Each scenario runs the real feedback service on an empty PostgreSQL database, with GitHub faked at its API.

  Scenario: The feedback service is healthy
    When I check the feedback service health
    Then it reports itself healthy with its database connected

  Scenario: A user submits feedback
    When I submit a rating of 5 in "UI/UX" saying "The catalog search is great"
    Then the feedback is accepted as "open" with a positive sentiment
    And the submission is counted for "UI/UX" with rating 5

  @known-gap-2871
  Scenario: Average sentiment per category is exported
    When I submit a rating of 5 in "UI/UX" saying "The catalog search is great"
    And an admin refreshes the metrics
    Then a positive average sentiment is exported for "UI/UX"

  Scenario: A rating must be between 1 and 5
    When I submit a rating of 6 in "UI/UX" saying "Off the scale"
    Then the feedback is refused because the rating must be between 1 and 5

  Scenario Outline: Feedback has a type
    When I submit a "<type>" in "Docs" saying "Please add an API example"
    Then the submission is <outcome>

    Examples:
      | type            | outcome                         |
      | feature_request | accepted as a "feature_request" |
      | bug_report      | accepted as a "bug_report"      |
      | rant            | refused as an unknown type      |

  Scenario: A bug report carries a screenshot and the user's browser
    When I submit a bug report with a screenshot from "Firefox 133" on "Mozilla/5.0"
    Then the feedback is accepted with a screenshot from "Firefox 133" on "Mozilla/5.0"
    And an admin can retrieve the same screenshot

  Scenario: Only an admin can read feedback
    Given feedback has been submitted
    Then listing feedback without a token is refused with 401
    And listing feedback with the wrong token is refused with 403
    And an admin can list the feedback

  Scenario: An admin resolves feedback and the statistics follow
    Given ratings of 5 and 3 in "UI/UX" and 4 in "Docs" have been submitted
    When an admin marks the first feedback "resolved"
    Then the first feedback is "resolved"
    And the statistics show 3 submissions averaging 4 stars, 2 in "UI/UX" and 1 resolved

  Scenario: A bug report can open a GitHub issue
    When I submit a bug report in "Deploy" and ask for a GitHub issue
    Then a GitHub issue labelled "bug" and "category:deploy" is created
    And the feedback links to that issue
