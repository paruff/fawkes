Feature: Journey Mapping (AT-E3-005)
  As a product team member
  I want the platform's key user journeys mapped from research
  So that improvements target the moments that hurt users most

  Each scenario reads the journey maps under docs/research/journey-maps/.

  Scenario Outline: Each key journey is mapped from persona to improvement roadmap
    When I read the "<journey>" journey map
    Then it has the persona, the stages, the key insights, the validated research and the improvement roadmap

    Examples:
      | journey                       |
      | 01-developer-onboarding       |
      | 02-deploying-first-app        |
      | 03-debugging-production-issue |
      | 04-requesting-platform-feature |
      | 05-contributing-to-platform   |

  Scenario: The summary ties the journeys together and prioritises what to improve
    When I read the journey maps summary
    Then it links to all five journey maps
    And it has prioritised improvement opportunities and success metrics

  Scenario: A template is offered for mapping a new journey
    When I read the journey maps README
    Then it links to the journey map template

  @known-gap-2880
  Scenario: Every link in the journey maps leads somewhere
    Then every relative link in the journey maps resolves
