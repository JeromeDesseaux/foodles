from django.conf import settings
from django.db import models

from apps.warehouse.models import StockItem


class Cart(models.Model):
    """A time-limited shopping cart."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="carts")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)

    class Meta:
        app_label = "cart"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(expires_at__gt=models.F("created_at")),
                name="cart_expires_after_creation",
            ),
        ]

    def __str__(self) -> str:
        return f"Cart {self.id} (user={self.user_id})"


class CartItem(models.Model):
    """A stock unit reserved inside a cart (one-to-one with StockItem)."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    stock_item = models.OneToOneField(StockItem, on_delete=models.CASCADE, related_name="cart_item")

    class Meta:
        app_label = "cart"

    def __str__(self) -> str:
        return f"CartItem {self.id} (cart={self.cart_id})"
