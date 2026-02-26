"""Cart reservation operations.

Uses select_for_update() for concurrency control. In a multi-database or
multi-worker deployment, a distributed lock (e.g. Redlock) would replace
the row-level lock to prevent double-reservation across processes.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.cart.models import Cart, CartItem
from apps.warehouse.models import StockItem


def add_to_cart(user_id: int, stock_item_id: int) -> tuple[Cart, CartItem]:
    """Reserve a stock item in the client's cart.

    Uses select_for_update on the stock item to prevent double-reservation.
    Creates a cart if none exists.
    """
    with transaction.atomic():
        try:
            StockItem.objects.select_for_update().get(pk=stock_item_id)
        except StockItem.DoesNotExist:
            raise ValueError("Stock item not found") from None

        cart = Cart.objects.filter(user_id=user_id, expires_at__gt=timezone.now()).first()
        if cart is None:
            cart_ttl = getattr(settings, "CART_TTL_SECONDS", 900)
            expires_at = datetime.now(tz=UTC) + timedelta(seconds=cart_ttl)
            cart = Cart.objects.create(user_id=user_id, expires_at=expires_at)

        if CartItem.objects.filter(cart=cart, stock_item_id=stock_item_id).exists():
            raise ValueError("Stock item already in cart")

        cart_item = CartItem.objects.create(cart=cart, stock_item_id=stock_item_id)
        return cart, cart_item


def remove_from_cart(user_id: int, stock_item_id: int) -> None:
    """Release a previously reserved stock item from the client's cart."""
    cart = Cart.objects.filter(user_id=user_id, expires_at__gt=timezone.now()).first()
    if cart is None:
        raise ValueError("No active cart")
    try:
        cart_item = CartItem.objects.get(cart=cart, stock_item_id=stock_item_id)
    except CartItem.DoesNotExist:
        raise ValueError("Item not in cart") from None
    cart_item.delete()


def view_cart(user_id: int) -> tuple[Cart | None, Any]:
    """Return the client's active cart and its reserved items."""
    cart = Cart.objects.filter(user_id=user_id, expires_at__gt=timezone.now()).first()
    if cart is None:
        return None, []
    items = list(CartItem.objects.filter(cart=cart))
    return cart, items


def release_expired_carts() -> None:
    """Periodic cleanup: release all reservations in expired carts and delete them."""
    expired_carts = Cart.objects.filter(expires_at__lte=timezone.now())
    for cart in expired_carts:
        CartItem.objects.filter(cart=cart).delete()
        cart.delete()
