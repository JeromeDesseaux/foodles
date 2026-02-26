from django.conf import settings
from django.db import models

from apps.cart.models import Cart
from apps.warehouse.models import StockItem


class Purchase(models.Model):
    """A completed order created from a cart checkout.

    Uses SET_NULL on cart because the cart is deleted after checkout.
    The purchase must survive independently.
    """

    class PurchaseStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        FAILED = "failed", "Failed"
        COMPLETED = "completed", "Completed"
        REFUNDED = "refunded", "Refunded"

    cart = models.ForeignKey(Cart, on_delete=models.SET_NULL, null=True, blank=True, related_name="purchases")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="purchases")
    purchased_at = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=PurchaseStatus.choices, default=PurchaseStatus.PENDING)

    class Meta:
        app_label = "order"
        ordering = ["-purchased_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name="purchase_total_amount_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return f"Purchase {self.id} (user={self.user_id})"


class PurchaseItem(models.Model):
    """A single stock unit included in a purchase with its price snapshot."""

    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="items")
    stock_item = models.ForeignKey(StockItem, on_delete=models.CASCADE, related_name="purchase_items")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "order"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(unit_price__gte=0),
                name="purchase_item_unit_price_non_negative",
            ),
            models.UniqueConstraint(
                fields=["purchase", "stock_item"],
                name="purchase_item_unique_stock_item_per_purchase",
            ),
        ]

    def __str__(self) -> str:
        return f"PurchaseItem {self.id} (purchase={self.purchase_id})"
