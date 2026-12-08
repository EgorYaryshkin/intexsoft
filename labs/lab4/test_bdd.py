import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from main import coins_count, make_change

scenarios("features/change.feature")


@pytest.fixture
def context():
    return {}


@given("the change dispenser is ready")
def dispenser_ready(context):
    context["result"] = None
    context["count"] = None
    context["error"] = None


@when(parsers.parse("I request change for {amount:d}"))
def request_change(context, amount):
    try:
        context["result"] = make_change(amount)
        context["count"] = coins_count(amount)
    except ValueError as exc:
        context["error"] = exc


@then(parsers.parse("total coins count should be {expected_count:d}"))
def check_total_count(context, expected_count):
    assert context["error"] is None
    assert context["count"] == expected_count


@then(
    parsers.parse(
        "coins breakdown should be {c10:d} of 10, {c5:d} of 5, {c2:d} of 2, {c1:d} of 1"
    )
)
def check_breakdown(context, c10, c5, c2, c1):
    assert context["result"] == {10: c10, 5: c5, 2: c2, 1: c1}


@then("a ValueError should be raised")
def check_value_error(context):
    assert isinstance(context["error"], ValueError)
