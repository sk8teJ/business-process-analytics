import pytest

from scripts.process_stages import build_process_stages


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
