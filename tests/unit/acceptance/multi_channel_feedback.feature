Feature: Multi-Channel Feedback System (AT-E3-003)
  As a platform team
  I want every feedback channel wired to one central feedback service
  So that users can give feedback where they work and all of it is centralised and actionable

  Each scenario reads the repository's manifests, CLI defaults and dashboard. How each channel behaves is described
  next to it: services/feedback (widget, automation), services/feedback-bot and services/feedback-cli.

  Scenario: Every channel sends feedback to the central feedback service
    Given the central feedback service's address in the cluster
    Then the Mattermost bot sends feedback to that address
    And the feedback CLI sends feedback to that address by default
    And the automation job calls that address
    And Backstage proxies the widget's "/feedback/api" to that address

  Scenario: Validated feedback is turned into issues every 15 minutes
    When I look at the automation job
    Then it runs every 15 minutes
    And it asks the feedback service to process validated feedback with the admin token

  Scenario: The feedback dashboard charts only metrics the feedback service exports
    When I look at the feedback analytics dashboard
    Then every metric it charts is defined by the feedback service

  Scenario: Prometheus scrapes the feedback service and the bot
    Then the "feedback-service" ServiceMonitor scrapes its service's "http" port
    And the "feedback-bot" ServiceMonitor scrapes its service's "http" port

  @known-gap-2875
  Scenario: The central feedback service is deployed with its channels
    Then the feedback service is synced to the cluster like the bot and the dashboard
