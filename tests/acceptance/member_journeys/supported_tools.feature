@AC-CP-04 @v1.0 @wip
Feature: Adopters know exactly which tools Fawkes supports (AC-CP-04)
  As an adopter choosing what to bring
  I want one list of supported tools and how deeply each works
  So that I know before I start what Fawkes will do with my tools

  Scenario: The supported-tools doc matches what ships
    When I read the supported-tools doc
    Then every tool lists its depth (link, status or DORA) and the standard it uses
    And a test fails when the doc and the shipped configuration disagree
