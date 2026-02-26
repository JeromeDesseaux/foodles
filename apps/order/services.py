"""Order and purchase operations.

Uses transaction.atomic() directly for atomicity. In a larger system, a
UnitOfWork pattern would allow coordinating multiple repositories within
a single transaction boundary.
"""

from decimal import Decimal
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.cart.models import Cart, CartItem
from apps.order.models import Purchase, PurchaseItem


def create_purchase(user_id: int) -> tuple[Purchase, list[PurchaseItem]]:
    """Convert the client's active cart into a purchase atomically.

    Snapshots product prices, creates Purchase + PurchaseItems,
    clears cart items, and deletes the cart.
    """
    cart = Cart.objects.filter(user_id=user_id, expires_at__gt=timezone.now()).first()
    if cart is None:
        raise ValueError("No active cart")

    cart_items = list(CartItem.objects.filter(cart=cart).select_related("stock_item__product"))
    if not cart_items:
        raise ValueError("Cart is empty")

    # Collect prices before the atomic block
    item_prices: list[tuple[int, Decimal]] = []
    total_amount = Decimal("0")
    for ci in cart_items:
        stock_item = ci.stock_item
        product = stock_item.product
        item_prices.append((stock_item.pk, product.price))
        total_amount += product.price

    with transaction.atomic():
        purchase = Purchase.objects.create(cart_id=cart.pk, user_id=user_id, total_amount=total_amount)
        purchase_items = []
        for stock_item_id, unit_price in item_prices:
            pi = PurchaseItem.objects.create(purchase=purchase, stock_item_id=stock_item_id, unit_price=unit_price)
            purchase_items.append(pi)
        CartItem.objects.filter(cart=cart).delete()
        cart.delete()
        return purchase, purchase_items


def list_purchases(user_id: int) -> Any:
    """Return all purchases for a given user, newest first."""
    return list(Purchase.objects.filter(user_id=user_id))


def get_purchase_detail(purchase_id: int, user_id: int) -> tuple[Purchase, list[PurchaseItem]]:
    """Return a single purchase with its line items, scoped to the requesting user."""
    try:
        purchase = Purchase.objects.get(pk=purchase_id)
    except Purchase.DoesNotExist:
        raise ValueError("Purchase not found") from None
    if purchase.user_id != user_id:
        raise ValueError("Purchase not found")
    items = list(PurchaseItem.objects.filter(purchase=purchase))
    return purchase, items
