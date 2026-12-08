Feature: Product Analytics Platform
  As a platform team member
  I want privacy-respecting analytics of how the platform is used
  So that I can make data-driven decisions about platform improvements

  Plausible is deferred, so these scenarios check how it and Backstage are configured to work together.

  Scenario: Analytics respects privacy
    When I look at the analytics configuration
    Then public sign-up is disabled and logins are required
    And failed login attempts are not logged

  Scenario: Backstage reports usage to Plausible
    When I look at the Backstage configuration
    Then Backstage reports as "backstage.fawkes.idp" using the script from Plausible's own address
    And Backstage forwards "/plausible/api" to the Plausible service

  Scenario: Analytics data is stored on the platform databases
    When I look at the analytics configuration
    Then Plausible keeps its accounts in the shared Postgres database "plausible_db" with its own stored login
    And it keeps its events in the bundled ClickHouse

  @known-gap-2860
  Scenario: No analytics credentials are committed to the repository
    When I look at the analytics configuration
    Then its admin password and secret key come from the secret store, not the repository
