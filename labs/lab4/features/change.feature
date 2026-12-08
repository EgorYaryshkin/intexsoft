Feature: Coin change dispenser

  Scenario: Dispense change for zero amount
    Given the change dispenser is ready
    When I request change for 0
    Then total coins count should be 0
    And coins breakdown should be 0 of 10, 0 of 5, 0 of 2, 0 of 1

  Scenario: Dispense change for a typical amount
    Given the change dispenser is ready
    When I request change for 18
    Then total coins count should be 4
    And coins breakdown should be 1 of 10, 1 of 5, 1 of 2, 1 of 1

  Scenario: Dispense change for exact coin nominal
    Given the change dispenser is ready
    When I request change for 25
    Then total coins count should be 3
    And coins breakdown should be 2 of 10, 1 of 5, 0 of 2, 0 of 1

  Scenario: Reject negative amount
    Given the change dispenser is ready
    When I request change for -5
    Then a ValueError should be raised
