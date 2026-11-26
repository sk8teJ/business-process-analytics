import pytest
from datetime import datetime, timedelta

from scripts.process_stages import (
    build_process_stages,
    build_shipment_schedule,
)


@pytest.mark.parametrize(
    ("order_status", "payment_status", "expected"),
    [
        (
            "new",
            "successful",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "completed"),
                ("Warehouse", "Order picking", "in_progress"),
            ],
        ),
        (
            "processing",
            "pending",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "in_progress"),
            ],
        ),
        (
            "processing",
            "failed",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "failed"),
            ],
        ),
        (
            "shipped",
            "successful",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "completed"),
                ("Warehouse", "Order picking", "completed"),
                ("Delivery", "Order delivery", "in_progress"),
            ],
        ),
        (
            "delivered",
            "successful",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "completed"),
                ("Warehouse", "Order picking", "completed"),
                ("Delivery", "Order delivery", "completed"),
            ],
        ),
        (
            "cancelled",
            "failed",
            [
                ("Sales", "Order registration", "completed"),
                ("Payment", "Payment processing", "failed"),
            ],
        ),
    ],
)
def test_build_process_stages_matches_order_and_payment_state(
    order_status, payment_status, expected
):
    assert build_process_stages(order_status, payment_status) == expected


@pytest.mark.parametrize(
    ("order_status", "payment_status"),
    [
        ("unknown", "successful"),
        ("new", "refunded"),
        ("cancelled", "successful"),
        ("shipped", "pending"),
        ("delivered", "failed"),
    ],
)
def test_build_process_stages_rejects_invalid_state_combinations(
    order_status, payment_status
):
    with pytest.raises(ValueError):
        build_process_stages(order_status, payment_status)


@pytest.mark.parametrize("order_status", ["new", "processing", "cancelled"])
def test_build_shipment_schedule_omits_orders_that_have_not_shipped(
    order_status,
):
    assert build_shipment_schedule(
        order_status, datetime(2025, 1, 1)
    ) is None


def test_build_shipment_schedule_for_shipped_order_has_no_delivery_timestamp(
    monkeypatch,
):
    monkeypatch.setattr("scripts.process_stages.random.randint", lambda *_: 2)
    monkeypatch.setattr(
        "scripts.process_stages.random.choice", lambda values: values[0]
    )
    order_date = datetime(2025, 1, 1)

    schedule = build_shipment_schedule("shipped", order_date)

    assert schedule == (
        order_date + timedelta(hours=2),
        order_date + timedelta(hours=2, days=2),
        None,
        "in_transit",
    )


def test_build_shipment_schedule_for_delivered_order_has_consistent_timestamps(
    monkeypatch,
):
    monkeypatch.setattr(
        "scripts.process_stages.random.randint",
        lambda *_: 2,
    )
    monkeypatch.setattr("scripts.process_stages.random.random", lambda: 0.0)
    order_date = datetime(2025, 1, 1)

    schedule = build_shipment_schedule("delivered", order_date)

    assert schedule is not None
    shipped_at, promised_at, delivered_at, status = schedule
    assert shipped_at == order_date + timedelta(hours=2)
    assert promised_at == shipped_at + timedelta(days=2)
    assert delivered_at == promised_at + timedelta(hours=2)
    assert status == "delayed"


def test_build_shipment_schedule_rejects_unknown_order_status():
    with pytest.raises(ValueError, match="Unsupported order status"):
        build_shipment_schedule("unknown", datetime(2025, 1, 1))
