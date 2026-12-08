Feature: Customer Advisory Board
  As a product team member
  I want the Customer Advisory Board's charter and working documents published and complete
  So that prospective members can find out what joining means and how to join

  Each scenario reads the CAB documents under docs/.

  Scenario: The charter covers what a prospective member needs to know
    When I read the CAB charter
    Then it has these sections:
      | Board Composition      |
      | Membership Process     |
      | Meeting Cadence        |
      | Feedback Process       |
      | Communication Channels |
      | Confidentiality and IP |
      | Recognition            |
      | Success Metrics        |

  Scenario: The charter states the board's size, rhythm and channel
    When I read the CAB charter
    Then it says the board has 5-7 members
    And it says the board meets quarterly for 2 hours
    And it names the private Mattermost channel "#cab-advisory-board"

  Scenario: The charter links to each of the board's templates
    When I read the CAB charter
    Then it links to the nomination template, meeting agenda, feedback form and welcome packet

  Scenario: Every link in the CAB documents leads somewhere
    Then every relative link in the charter, member directory, templates, welcome packet and how-to guide resolves
