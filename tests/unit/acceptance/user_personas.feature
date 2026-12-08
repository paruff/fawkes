Feature: User Personas
  As a product team member
  I want research-based personas for the platform's main users
  So that design and roadmap decisions start from who the users are

  Each scenario reads the personas under docs/research/personas/.

  Scenario Outline: Each persona covers who the user is and what they need
    When I read the "<persona>" persona
    Then it covers:
      | Role and Responsibilities   |
      | Goals and Motivations       |
      | Pain Points and Frustrations|
      | Tools and Workflows         |
      | Behaviors and Preferences   |
      | Needs from the Platform     |
      | Journey Touchpoints         |

    Examples:
      | persona               |
      | platform-developer    |
      | application-developer |
      | platform-consumer     |

  Scenario: Each persona is validated with research
    When I read the persona validation
    Then it has a section validating each of the three personas
    And it has a persona update schedule

  Scenario: The personas are listed with a template for new ones
    When I read the personas README
    Then it links to each of the three personas and the persona template

  @known-gap-2880
  Scenario: Every link in the personas leads somewhere
    Then every relative link in the personas resolves
