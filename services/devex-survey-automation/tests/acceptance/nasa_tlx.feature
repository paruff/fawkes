Feature: NASA-TLX Cognitive Load Assessment
  As a platform developer
  I want to rate the cognitive load of a platform task right after doing it
  So that the platform team can measure and reduce developer workload

  Each scenario runs the real DevEx survey service on an empty PostgreSQL database.

  Scenario: The assessment form asks for the six NASA-TLX dimensions
    When I open the assessment form
    Then it has a 0 to 100 slider for each of:
      | Mental Demand   |
      | Physical Demand |
      | Temporal Demand |
      | Performance     |
      | Effort          |
      | Frustration     |
    And it has optional duration and comment fields

  Scenario: A submitted assessment is stored with its overall workload
    When "dev-1" rates a "pr_review" task 45 mental, 15 physical, 30 temporal, 85 performance, 40 effort, 20 frustration
    Then the assessment is stored with an overall workload of 27.5
    And the submission is counted for "pr_review"

  Scenario Outline: Each dimension must be between 0 and 100
    When "dev-1" submits a "deployment" assessment with <dimension> at <value>
    Then the assessment is <outcome>

    Examples:
      | dimension       | value | outcome  |
      | mental_demand   | 150   | rejected |
      | physical_demand | -10   | rejected |
      | frustration     | 50    | accepted |

  Scenario: Workload is reported per task type
    Given "dev-1" rates a "deployment" task with an overall workload of 60
    And "dev-2" rates a "deployment" task with an overall workload of 40
    And "dev-1" rates a "build" task with an overall workload of 20
    When I ask for workload by task type
    Then "deployment" shows 2 assessments averaging 50
    And "build" shows 1 assessment averaging 20

  Scenario: The cognitive load dashboard charts only metrics the service exports
    Given "dev-1" rates a "deployment" task with an overall workload of 60
    Then every metric on the NASA-TLX dashboard is exported by the service

  @known-gap-2878
  Scenario: The exported workload for a task type is its average
    Given "dev-1" rates a "deployment" task with an overall workload of 60
    And "dev-2" rates a "deployment" task with an overall workload of 40
    Then the exported overall workload for "deployment" is 50

  @known-gap-2878
  Scenario: One developer's ratings are not visible to anyone who asks
    Given "dev-1" rates a "deployment" task with an overall workload of 60
    When someone lists assessments without signing in
    Then no developer is identified

  @known-gap-2878
  Scenario: The platform team is alerted when a task type's workload is high
    Then a Prometheus alert fires when a task type's overall workload is above 70
