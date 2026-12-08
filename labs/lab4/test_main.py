import pytest
from main import coins_count, make_change


def test_make_change_zero():
    assert make_change(0) == {10: 0, 5: 0, 2: 0, 1: 0}


def test_make_change_typical_amounts():
    assert make_change(18) == {10: 1, 5: 1, 2: 1, 1: 1}
    assert make_change(37) == {10: 3, 5: 1, 2: 1, 1: 0}


def test_make_change_exact_nominals():
    assert make_change(10) == {10: 1, 5: 0, 2: 0, 1: 0}
    assert make_change(5) == {10: 0, 5: 1, 2: 0, 1: 0}
    assert make_change(2) == {10: 0, 5: 0, 2: 1, 1: 0}
    assert make_change(1) == {10: 0, 5: 0, 2: 0, 1: 1}


def test_make_change_negative_raises():
    with pytest.raises(ValueError, match="amount must be >= 0"):
        make_change(-1)


def test_coins_count_zero():
    assert coins_count(0) == 0


def test_coins_count_typical():
    assert coins_count(18) == 4
    assert coins_count(25) == 3


def test_coins_count_negative_raises():
    with pytest.raises(ValueError, match="amount must be >= 0"):
        coins_count(-10)
