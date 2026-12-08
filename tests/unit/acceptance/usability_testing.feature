Feature: Usability Testing
  As a product team member
  I want a usability testing guide with ready-to-use templates
  So that anyone on the team can run a consistent, ethical usability test

  Each scenario reads the usability testing guide and its templates under docs/.

  Scenario: The guide links to every template a test needs
    When I read the usability testing guide
    Then it links to the test script, observation checklist, analysis template and participant screener

  Scenario Outline: Each template has the sections a session needs
    When I read the "<template>" template
    Then it has the "<first>" and "<second>" sections

    Examples:
      | template                        | first                     | second                          |
      | usability-test-script           | Tasks                     | Post-Task Questions (10 minutes) |
      | usability-observation-checklist | Task Performance Tracking | Usability Issues Log            |
      | usability-analysis-template     | Issue Catalog             | Recommendations                 |
      | participant-screener            | Screener Questions        | Recruitment Selection Criteria  |

  Scenario: Participants consent before a session is recorded
    When I read the usability testing guide
    Then it asks for explicit consent to participate and to record
    And it points to the consent form

  @known-gap-2880
  Scenario: Every link in the guide and templates leads somewhere
    Then every relative link in the usability guide and templates resolves
