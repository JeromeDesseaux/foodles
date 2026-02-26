import pytest
from rest_framework import status

from tests.factories import CartFactory, CartItemFactory, PurchaseFactory, PurchaseItemFactory, StockItemFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestCreatePurchaseAPI:
    def test_client_can_purchase(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        cart = CartFactory(user=client_user)
        stock_item = StockItemFactory()
        CartItemFactory(cart=cart, stock_item=stock_item)
        response = authenticated_client_client.post("/api/v1/orders/purchase/")
        assert response.status_code == status.HTTP_201_CREATED
        assert "total_amount" in response.data["purchase"]
        assert "unit_price" in response.data["items"][0]

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.post("/api/v1/orders/purchase/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_rejected(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.post("/api/v1/orders/purchase/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_no_cart_returns_400(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_client_client.post("/api/v1/orders/purchase/")
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.integration
@pytest.mark.django_db
class TestListPurchasesAPI:
    def test_client_can_list_purchases(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        PurchaseFactory.create_batch(2, user=client_user)
        response = authenticated_client_client.get("/api/v1/orders/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        assert "total_amount" in response.data[0]
        assert "status" in response.data[0]

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.get("/api/v1/orders/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.integration
@pytest.mark.django_db
class TestPurchaseDetailAPI:
    def test_client_can_view_detail(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        purchase = PurchaseFactory(user=client_user)
        PurchaseItemFactory(purchase=purchase)
        response = authenticated_client_client.get(f"/api/v1/orders/{purchase.pk}/")
        assert response.status_code == status.HTTP_200_OK
        assert "total_amount" in response.data["purchase"]
        assert "unit_price" in response.data["items"][0]

    def test_wrong_user_returns_404(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        purchase = PurchaseFactory()  # different user
        response = authenticated_client_client.get(f"/api/v1/orders/{purchase.pk}/")
        assert response.status_code == status.HTTP_404_NOT_FOUND
