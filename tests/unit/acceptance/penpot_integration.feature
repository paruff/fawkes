Feature: Penpot Design Tool Integration (AT-E3-004)
  As a designer and developer
  I want Penpot wired into Backstage and the design system
  So that designs and the components that implement them stay in step

  Each scenario reads the Penpot manifests (platform/apps-deferred/penpot), the Backstage config, the component mapping
  and the design-to-code guide.

  Scenario Outline: Each Penpot part runs with its port, limits and health checks
    When I look at the "<part>" deployment
    Then it listens on port <port> with limits of <cpu> CPU and <memory> memory
    And its health is checked at "<health>"

    Examples:
      | part            | port | cpu   | memory | health       |
      | penpot-backend  | 6060 | 1000m | 2Gi    | /api/_health |
      | penpot-frontend | 80   | 500m  | 512Mi  | /            |
      | penpot-exporter | 6061 | 500m  | 1Gi    | /            |

  Scenario: Penpot is reachable at its host, with the API on the backend
    When I look at the Penpot ingress
    Then "penpot.fawkes.local/api" goes to the backend and "penpot.fawkes.local/" to the frontend, over TLS

  Scenario: Designs and exports are kept on a persistent volume
    Then Penpot stores its assets on the "penpot-data" volume mounted in the backend

  Scenario: Backstage reaches the Penpot API through its proxy
    Then Backstage proxies "/penpot/api" to the Penpot backend service's API

  Scenario: Penpot components map onto real design system components
    When I read the Penpot component mapping
    Then it maps at least 10 Penpot components
    And every mapped design system component exists in the design system

  Scenario: The design-to-code workflow is documented for every role
    When I read the design-to-code workflow guide
    Then it has guidance for designers, developers and QA, and troubleshooting

  @known-gap-2882
  Scenario: Penpot's credentials are not committed to the repository
    Then Penpot's database password and secret key come from OpenBao, not the manifests
