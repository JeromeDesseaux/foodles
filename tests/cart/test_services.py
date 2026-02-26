from datetime import timedelta

import pytest
from apps.cart.models import Cart, CartItem
from apps.cart.services import add_to_cart, release_expired_carts, remove_from_cart, view_cart
from django.utils import timezone

from tests.factories import CartFactory, CartItemFactory, StockItemFactory, UserFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestAddToCart:
    def test_add_to_cart_success(self) -> None:
        user = UserFactory()
        stock_item = StockItemFactory()
        cart, cart_item = add_to_cart(user.pk, stock_item.pk)
        assert cart.user_id == user.pk
        assert cart_item.stock_item_id == stock_item.pk

    def test_add_nonexistent_stock_item_raises(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="not found"):
            add_to_cart(user.pk, 9999)

    def test_add_duplicate_raises(self) -> None:
        user = UserFactory()
        stock_item = StockItemFactory()
        add_to_cart(user.pk, stock_item.pk)
        with pytest.raises(ValueError, match="already in cart"):
            add_to_cart(user.pk, stock_item.pk)


@pytest.mark.integration
@pytest.mark.django_db
class TestRemoveFromCart:
    def test_remove_from_cart_success(self) -> None:
        user = UserFactory()
        cart = CartFactory(user=user)
        stock_item = StockItemFactory()
        CartItemFactory(cart=cart, stock_item=stock_item)
        remove_from_cart(user.pk, stock_item.pk)

    def test_remove_no_active_cart_raises(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="No active cart"):
            remove_from_cart(user.pk, 9999)

    def test_remove_item_not_in_cart_raises(self) -> None:
        user = UserFactory()
        CartFactory(user=user)
        with pytest.raises(ValueError, match="not in cart"):
            remove_from_cart(user.pk, 9999)


@pytest.mark.integration
@pytest.mark.django_db
class TestViewCart:
    def test_view_cart_with_items(self) -> None:
        user = UserFactory()
        cart = CartFactory(user=user)
        CartItemFactory.create_batch(2, cart=cart)
        result_cart, items = view_cart(user.pk)
        assert result_cart is not None
        assert len(items) == 2

    def test_view_empty_cart(self) -> None:
        user = UserFactory()
        result_cart, items = view_cart(user.pk)
        assert result_cart is None
        assert items == []


@pytest.mark.integration
@pytest.mark.django_db
class TestReleaseExpiredCarts:
    def test_release_expired_carts(self) -> None:
        user = UserFactory()
        expired_cart = CartFactory(user=user, expires_at=timezone.now() + timedelta(minutes=1))
        Cart.objects.filter(pk=expired_cart.pk).update(
            created_at=timezone.now() - timedelta(minutes=10),
            expires_at=timezone.now() - timedelta(minutes=1),
        )
        CartItemFactory(cart=expired_cart)
        release_expired_carts()
        assert Cart.objects.count() == 0
        assert CartItem.objects.count() == 0
