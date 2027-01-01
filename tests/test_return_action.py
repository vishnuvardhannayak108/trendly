import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.order_service import OrderService
from tools.eligibility_check import EligibilityCheck
from tools.order_lookup import OrderLookup
from tools.return_action import ReturnAction


@pytest.fixture
def orders():
    service = OrderService()
    # Keep delivered orders inside the 30-day window whatever today's date is
    for order in service.orders.values():
        if order.delivered_at:
            order.delivered_at = datetime.now(timezone.utc) - timedelta(days=5)
    return service


@pytest.fixture
def returns(orders):
    return ReturnAction(EligibilityCheck(OrderLookup(orders)))


@pytest.mark.parametrize("order_id, reason", [
    ("TR-4521", "in_transit"),
    ("TR-4526", "human agent"),
    ("TR-4527", "Jewellery"),
    ("TR-4528", "Final sale"),
    ("TR-4529", "Cancelled"),
    ("TR-0000", "not found"),
])
def test_ineligible_orders_are_refused(returns, order_id, reason):
    result = returns.create_return(order_id)
    assert result.status is False
    assert reason in result.message


def test_expired_window_is_refused(orders, returns):
    orders.get_order("TR-4530").delivered_at -= timedelta(days=30)
    assert returns.create_return("TR-4530").status is False


def test_eligible_order_is_created(returns):
    result = returns.create_return("TR-4530")
    assert result.status is True
    assert result.data["order_id"] == "TR-4530"
