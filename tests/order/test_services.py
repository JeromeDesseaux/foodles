from decimal import Decimal

import pytest
from apps.order.services import create_purchase, get_purchase_detail, list_purchases

from tests.factories import (
    CartFactory,
    CartItemFactory,
    PurchaseFactory,
    PurchaseItemFactory,
    StockItemFactory,
    UserFactory,
)


@pytest.mark.integration
@pytest.mark.django_db
class TestCreatePurchase:
    def test_create_purchase_success(self) -> None:
        user = UserFactory()
        cart = CartFactory(user=user)
        stock_item = StockItemFactory()
        CartItemFactory(cart=cart, stock_item=stock_item)
        purchase, items = create_purchase(user.pk)
        assert purchase.user_id == user.pk
        assert len(items) == 1
        assert items[0].stock_item_id == stock_item.pk
        assert items[0].unit_price == stock_item.product.price
        assert purchase.total_amount == stock_item.product.price

    def test_create_purchase_multiple_items(self) -> None:
        user = UserFactory()
        cart = CartFactory(user=user)
        si1 = StockItemFactory()
        si2 = StockItemFactory()
        CartItemFactory(cart=cart, stock_item=si1)
        CartItemFactory(cart=cart, stock_item=si2)
        purchase, items = create_purchase(user.pk)
        assert len(items) == 2
        expected_total = si1.product.price + si2.product.price
        assert purchase.total_amount == expected_total

    def test_create_purchase_no_cart_raises(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="No active cart"):
            create_purchase(user.pk)

    def test_create_purchase_empty_cart_raises(self) -> None:
        user = UserFactory()
        CartFactory(user=user)
        with pytest.raises(ValueError, match="Cart is empty"):
            create_purchase(user.pk)


@pytest.mark.integration
@pytest.mark.django_db
class TestListPurchases:
    def test_list_purchases(self) -> None:
        user = UserFactory()
        PurchaseFactory.create_batch(3, user=user)
        result = list_purchases(user.pk)
        assert len(result) == 3


@pytest.mark.integration
@pytest.mark.django_db
class TestGetPurchaseDetail:
    def test_get_detail_success(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        PurchaseItemFactory(purchase=purchase)
        result_purchase, items = get_purchase_detail(purchase.pk, user.pk)
        assert result_purchase.id == purchase.pk
        assert len(items) == 1
        assert result_purchase.total_amount == Decimal("9.99")

    def test_get_detail_wrong_user_raises(self) -> None:
        user = UserFactory()
        other_user = UserFactory()
        purchase = PurchaseFactory(user=other_user)
        with pytest.raises(ValueError, match="not found"):
            get_purchase_detail(purchase.pk, user.pk)

    def test_get_detail_nonexistent_raises(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="not found"):
            get_purchase_detail(9999, user.pk)
