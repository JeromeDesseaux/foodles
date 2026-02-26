from django.db import models

from apps.order.models import Purchase
from apps.warehouse.models import StockItem


class Refund(models.Model):
    """Django model for a refund request with status tracking and a uniqueness constraint."""

    class RefundStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="refunds")
    stock_item = models.ForeignKey(StockItem, on_delete=models.CASCADE, related_name="refunds")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=RefundStatus.choices, default=RefundStatus.PENDING)
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "finance"
        constraints = [
            models.UniqueConstraint(fields=["purchase", "stock_item"], name="unique_refund_per_purchase_stock_item"),
            models.CheckConstraint(
                condition=models.Q(amount__gte=0),
                name="refund_amount_non_negative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(status="pending", processed_at__isnull=True)
                    | models.Q(status="completed", processed_at__isnull=False)
                    | models.Q(status="failed", processed_at__isnull=False)
                ),
                name="refund_processed_at_matches_status",
            ),
        ]

    def __str__(self) -> str:
        """Return refund id and current status."""
        return f"Refund {self.id} ({self.status})"
