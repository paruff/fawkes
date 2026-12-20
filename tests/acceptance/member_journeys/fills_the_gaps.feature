@AC-1.0-02 @v1.0 @wip
Feature: Fawkes fills the gaps in a team's tools (AC-1.0-02, draft)
  As a team that has some tools but not others
  I want Fawkes to provide what is missing
  So that we get a whole delivery platform without replacing what works

  The 1.0 milestone names AC-1.0-02 but the roadmap does not define it yet; these scenarios
  follow the milestone's "Fawkes fills the gaps" wording and change when the criterion is written.

  Scenario Outline: A team without a tool in a category gets Fawkes's own
    Given my team has no <category> tool
    When I onboard my service
    Then Fawkes provides <component> for it
    And my service page links it like any of my own tools

    Examples:
      | category      | component          |
      | observability | Prometheus/Grafana |
      | security      | Trivy scanning     |
      | CI/CD         | Tekton and Argo CD |
      | registry      | Harbor             |
