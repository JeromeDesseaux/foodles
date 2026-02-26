"""Finance and refund operations.

The refund gateway (HttpRefundGateway) is kept as a separate class since it
represents a genuine external integration boundary, facilitating testing with
mocks and potential retry/circuit-breaker patterns.
"""

from datetime import UTC, datetime
from typing import Any

from apps.finance.models import Refund
from apps.order.models import Purchase, PurchaseItem


def request_refund(user_id: int, purchase_id: int, stock_item_id: int, dispatch_task: bool = True) -> Refund:
    """Submit a refund request for a specific stock item in a purchase.

    Validates ownership, checks the item belongs to the purchase, and
    rejects duplicate requests. Dispatches async processing on success.
    """
    try:
        purchase = Purchase.objects.get(pk=purchase_id)
    except Purchase.DoesNotExist:
        raise ValueError("Purchase not found") from None
    if purchase.user_id != user_id:
        raise ValueError("Purchase not found")

    try:
        purchase_item = PurchaseItem.objects.get(purchase_id=purchase_id, stock_item_id=stock_item_id)
    except PurchaseItem.DoesNotExist:
        raise ValueError("Stock item not in this purchase") from None

    if Refund.objects.filter(purchase_id=purchase_id, stock_item_id=stock_item_id).exists():
        raise ValueError("Refund already requested for this item")

    refund = Refund.objects.create(
        purchase_id=purchase_id, stock_item_id=stock_item_id, amount=purchase_item.unit_price
    )

    if dispatch_task:
        from apps.finance.tasks.celery_tasks import refund_task

        refund_task.delay(refund.pk)

    return refund


def process_refund(refund_id: int, gateway: Any = None) -> None:
    """Call the external refund API and update status.

    Called by the Celery worker. If no gateway is provided, uses HttpRefundGateway.
    """
    try:
        refund = Refund.objects.get(pk=refund_id)
    except Refund.DoesNotExist:
        return
    if refund.status != Refund.RefundStatus.PENDING:
        return

    try:
        purchase = Purchase.objects.get(pk=refund.purchase_id)
    except Purchase.DoesNotExist:
        Refund.objects.filter(pk=refund_id).update(status=Refund.RefundStatus.FAILED, processed_at=datetime.now(tz=UTC))
        return

    if gateway is None:
        from apps.finance.gateway import HttpRefundGateway

        gateway = HttpRefundGateway()

    try:
        success = gateway.process_refund(amount=refund.amount, client_id=purchase.user_id)
        new_status = Refund.RefundStatus.COMPLETED if success else Refund.RefundStatus.FAILED
        Refund.objects.filter(pk=refund_id).update(status=new_status, processed_at=datetime.now(tz=UTC))
    except Exception:
        Refund.objects.filter(pk=refund_id).update(status=Refund.RefundStatus.FAILED, processed_at=datetime.now(tz=UTC))


def list_refunds(user_id: int) -> Any:
    """Return all refunds for purchases owned by the given user."""
    return list(Refund.objects.filter(purchase__user_id=user_id).order_by("-requested_at"))
