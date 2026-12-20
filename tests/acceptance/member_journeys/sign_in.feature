@AC-BETA-04 @v0.4 @wip
Feature: A member signs in with their team identity (AC-BETA-04, ADR-043)
  As a member of a delivery team
  I want to sign in to Backstage, Argo CD and Grafana once, as myself
  So that I see my team's work and can change only what my role allows

  On the dev clusters (LAN k3s and AKS dev) the member is a Dex test login, a dev-only exception to ADR-043.
  On a release, the same scenarios run with real GitHub team members.

  Background:
    Given I am signed in as a member of the "developers" team

  Scenario Outline: The member reaches each front door as themselves
    When I open <front door>
    Then it shows me signed in under my own name
    And it does not ask me for a separate password

    Examples:
      | front door |
      | Backstage  |
      | Argo CD    |
      | Grafana    |

  Scenario: A developer can sync staging but not production
    When I sync the "python-fawkes-path" application in staging
    Then Argo CD accepts the sync
    When I sync the "python-fawkes-path" application in production
    Then Argo CD refuses it because only an approver may sync production

  Scenario: A developer views Grafana dashboards but cannot edit them
    When I open the DORA metrics dashboard in Grafana
    Then I can read it
    And Grafana does not let me save changes to it

  Scenario: An approver can sync production
    Given I am signed in as a member of the "approvers" team
    When I sync the "python-fawkes-path" application in production
    Then Argo CD accepts the sync

  Scenario: Someone outside both teams gets no access
    Given I am signed in as someone in neither team
    When I open Argo CD
    Then I see no applications
    And Grafana gives me no role
