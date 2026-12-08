import pytest
from main import add_reading, average_usage, max_usage_month, monthly_usage


def test_add_reading_valid():
    readings = {}
    add_reading(readings, "2026-01", 100)
    add_reading(readings, "2026-02", 150)
    add_reading(readings, "2026-03", 150)
    assert readings == {"2026-01": 100, "2026-02": 150, "2026-03": 150}


def test_add_reading_zero_initial():
    readings = {}
    add_reading(readings, "2026-01", 0)
    assert readings == {"2026-01": 0}


def test_add_reading_negative_value():
    readings = {}
    with pytest.raises(ValueError, match="value must be >= 0"):
        add_reading(readings, "2026-01", -1)


def test_add_reading_month_out_of_order():
    readings = {"2026-02": 120}
    with pytest.raises(ValueError, match="month out of order"):
        add_reading(readings, "2026-01", 130)


def test_add_reading_less_than_previous():
    readings = {"2026-01": 120}
    with pytest.raises(ValueError, match="new reading must be >= previous"):
        add_reading(readings, "2026-02", 119)


def test_monthly_usage_empty_and_single():
    assert monthly_usage({}) == {}
    assert monthly_usage({"2026-01": 100}) == {}


def test_monthly_usage_multiple():
    readings = {"2026-01": 100, "2026-02": 180, "2026-03": 230}
    assert monthly_usage(readings) == {"2026-02": 80, "2026-03": 50}


def test_average_usage_valid():
    readings = {"2026-01": 100, "2026-02": 180, "2026-03": 240}
    assert average_usage(readings) == pytest.approx(70.0)


def test_average_usage_not_enough_readings():
    with pytest.raises(ValueError, match="need at least 2 readings"):
        average_usage({})
    with pytest.raises(ValueError, match="need at least 2 readings"):
        average_usage({"2026-01": 100})


def test_max_usage_month_valid():
    readings = {"2026-01": 100, "2026-02": 220, "2026-03": 290}
    assert max_usage_month(readings) == ("2026-02", 120)


def test_max_usage_month_not_enough_readings():
    with pytest.raises(ValueError, match="need at least 2 readings"):
        max_usage_month({})
    with pytest.raises(ValueError, match="need at least 2 readings"):
        max_usage_month({"2026-01": 100})
