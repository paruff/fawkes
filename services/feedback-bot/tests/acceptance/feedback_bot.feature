Feature: Mattermost Feedback Bot
  As a platform user
  I want to submit feedback through Mattermost
  So that I can easily provide input using natural language

  Each scenario sends the /feedback slash command to the real bot, with the feedback service faked at its API.

  Scenario: The bot is healthy
    When I check the bot health
    Then it reports itself healthy as "feedback-bot"

  Scenario: An empty command shows how to use the bot
    When "alex" sends "/feedback" with no text
    Then the reply explains the usage with examples
    And nothing is submitted to the feedback service

  Scenario Outline: The bot reads sentiment, category and rating from plain language
    When "alex" sends "/feedback <text>"
    Then the feedback service receives a <rating> star "<category>" feedback from "alex"
    And the reply shows a <sentiment> sentiment, the "<category>" category and <rating> stars

    Examples:
      | text                                          | sentiment | category      | rating |
      | The new UI is amazing! Love the dark mode.    | Positive  | UI            | 5      |
      | Rate it 5 stars! Documentation is excellent.  | Positive  | Documentation | 5      |
      | The deployment fails with error 500           | Negative  | Bug           | 1      |
      | This is terrible and completely broken        | Negative  | Bug           | 1      |
      | Security vulnerability in dependencies        | Positive  | Security      | 3      |

  Scenario Outline: Categories come from whole words and plain requests
    When "alex" sends "/feedback <text>"
    Then the feedback service receives feedback in "<category>"

    Examples:
      | text                                          | category        |
      | Builds are taking 20+ minutes, way too slow   | Performance     |
      | Would be great to have CSV export for metrics | Feature Request |

  Scenario: Feedback says it came from Mattermost
    When "alex" sends "/feedback The new UI is amazing! Love the dark mode."
    Then the feedback service receives "mattermost" as the source and "alex" as the user

  Scenario: An outage of the feedback service gets a friendly reply
    Given the feedback service is down
    When "alex" sends "/feedback The new UI is amazing! Love the dark mode."
    Then the reply says the feedback could not be submitted, without internals
    And the failure is counted

  Scenario: A configured token is enforced
    Given the bot's token is "s3cret"
    When "alex" sends "/feedback The new UI is amazing!" with token "wrong"
    Then the reply says the token is invalid
    And nothing is submitted to the feedback service
    When "alex" sends "/feedback The new UI is amazing!" with token "s3cret"
    Then the feedback service receives feedback in "UI"

  Scenario: A command without a token is rejected
    When "alex" sends "/feedback The new UI is amazing!" without a token
    Then the reply says the token is invalid
    And nothing is submitted to the feedback service

  Scenario: The bot refuses commands until a token is configured
    Given the bot has no token configured
    When "alex" sends "/feedback The new UI is amazing!" to the unconfigured bot
    Then the bot answers 503
    And nothing is submitted to the feedback service
