import pytest
from rest_framework import status

from tests.factories import CartFactory, CartItemFactory, StockItemFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestViewCartAPI:
    def test_client_can_view_cart(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        cart = CartFactory(user=client_user)
        CartItemFactory(cart=cart)
        response = authenticated_client_client.get("/api/v1/cart/")
        assert response.status_code == status.HTTP_200_OK

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.get("/api/v1/cart/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_rejected(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.get("/api/v1/cart/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.integration
@pytest.mark.django_db
class TestAddToCartAPI:
    def test_client_can_add_to_cart(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        stock_item = StockItemFactory()
        response = authenticated_client_client.post("/api/v1/cart/add/", {"stock_item_id": stock_item.pk})
        assert response.status_code == status.HTTP_201_CREATED

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.post("/api/v1/cart/add/", {"stock_item_id": 1})
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.integration
@pytest.mark.django_db
class TestRemoveFromCartAPI:
    def test_client_can_remove_from_cart(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        cart = CartFactory(user=client_user)
        stock_item = StockItemFactory()
        CartItemFactory(cart=cart, stock_item=stock_item)
        response = authenticated_client_client.post("/api/v1/cart/remove/", {"stock_item_id": stock_item.pk})
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.post("/api/v1/cart/remove/", {"stock_item_id": 1})
        assert response.status_code == status.HTTP_403_FORBIDDEN
