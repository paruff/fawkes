@alertmanager @notification @observability
Feature: Crash-looping pods notify a chat channel
  As a platform engineer
  I want a chat message when a pod crash-loops
  So that I hear about it without watching dashboards

  Scenario: A crash-loop alert has a way to reach chat
    Given the Prometheus stack is running
    Then a "KubePodCrashLooping" alert rule is loaded
    And the Alertmanager pod can read the chat webhook file
