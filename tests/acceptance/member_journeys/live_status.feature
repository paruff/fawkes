@AC-CP-02 @v0.8 @wip
Feature: The service page shows live status from the team's own tools (AC-CP-02)
  As a team that keeps its tools
  I want live status from them on my service page
  So that I check one place before a release or during an incident

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario Outline: Live status from a non-Fawkes tool in each category
    Given my service uses <tool> for <category>
    When I open its Backstage page
    Then it shows the current <category> status read from <tool>'s API
    And the read-only token for <tool> comes from OpenBao through External Secrets

    Examples:
      | category      | tool      |
      | source        | GitLab    |
      | planning      | Jira      |
      | CI            | Jenkins   |
      | observability | Datadog   |

  Scenario: No page with live status opens without signing in
    Given I am not signed in
    When I open a service page
    Then I am sent to sign in first
