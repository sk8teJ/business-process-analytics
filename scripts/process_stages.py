"""Map order, payment, and shipment states to synthetic process data."""

import random
from datetime import datetime, timedelta

ORDER_STATUSES = ("delivered", "shipped", "processing", "new", "cancelled")
PAYMENT_STATUSES = ("successful", "pending", "failed")


def build_process_stages(
    order_status: str,
    payment_status: str,
) -> list[tuple[str, str, str]]:
    """Return (department, event_type, status) rows for an order.

    Unpaid orders do not enter the warehouse, cancelled orders stop after
    payment, and delivery is only present once an order has shipped.
    """
    if order_status not in ORDER_STATUSES:
        raise ValueError(f"Unsupported order status: {order_status!r}")
    if payment_status not in PAYMENT_STATUSES:
        raise ValueError(f"Unsupported payment status: {payment_status!r}")
    if order_status == "cancelled" and payment_status != "failed":
        raise ValueError("Cancelled orders must have a failed payment.")
    if order_status in {"shipped", "delivered"} and payment_status != "successful":
        raise ValueError(
            "Shipped and delivered orders must have a successful payment."
        )

    payment_event_status = {
        "successful": "completed",
        "pending": "in_progress",
        "failed": "failed",
    }[payment_status]
    stages = [
        ("Sales", "Order registration", "completed"),
        ("Payment", "Payment processing", payment_event_status),
    ]

    if order_status != "cancelled" and payment_status == "successful":
        warehouse_status = (
            "in_progress"
            if order_status in {"new", "processing"}
            else "completed"
        )
        stages.append(("Warehouse", "Order picking", warehouse_status))

    if order_status in {"shipped", "delivered"}:
        delivery_status = (
            "in_progress" if order_status == "shipped" else "completed"
        )
        stages.append(("Delivery", "Order delivery", delivery_status))

    return stages


def build_shipment_schedule(
    order_status: str,
    order_date: datetime,
) -> tuple[datetime, datetime, datetime | None, str] | None:
    """Build shipment timestamps for orders that have actually shipped.

    New and processing orders have not been handed to a carrier yet, while
    cancelled orders never enter delivery. Returning None for these states
    prevents the delivery analytics from counting them as shipments.
    """
    if order_status not in ORDER_STATUSES:
        raise ValueError(f"Unsupported order status: {order_status!r}")
    if order_status in {"new", "processing", "cancelled"}:
        return None

    shipped_at = order_date + timedelta(hours=random.randint(2, 48))
    promised_at = shipped_at + timedelta(days=random.randint(2, 5))

    if order_status == "delivered":
        is_delayed = random.random() < 0.18
        delivered_at = promised_at + timedelta(
            hours=random.randint(2, 48)
            if is_delayed
            else -random.randint(1, 36)
        )
        delivery_status = "delayed" if is_delayed else "delivered"
    else:
        delivered_at = None
        delivery_status = random.choice(["in_transit", "delayed"])

    return shipped_at, promised_at, delivered_at, delivery_status
