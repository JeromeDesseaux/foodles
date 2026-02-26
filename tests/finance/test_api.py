from unittest.mock import patch

import pytest
from rest_framework import status

from tests.factories import PurchaseFactory, PurchaseItemFactory, RefundFactory, StockItemFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestRequestRefundAPI:
    @patch("apps.finance.tasks.refund_task")
    def test_client_can_request_refund(self, mock_task, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        purchase = PurchaseFactory(user=client_user)
        stock_item = StockItemFactory()
        PurchaseItemFactory(purchase=purchase, stock_item=stock_item)
        response = authenticated_client_client.post(
            "/api/v1/finance/refund/",
            {"purchase_id": purchase.pk, "stock_item_id": stock_item.pk},
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert "amount" in response.data

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.post("/api/v1/finance/refund/", {"purchase_id": 1, "stock_item_id": 1})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_rejected(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.post("/api/v1/finance/refund/", {"purchase_id": 1, "stock_item_id": 1})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.integration
@pytest.mark.django_db
class TestListRefundsAPI:
    def test_client_can_list_refunds(self, authenticated_client_client, client_user) -> None:  # type: ignore[no-untyped-def]
        purchase = PurchaseFactory(user=client_user)
        RefundFactory.create_batch(2, purchase=purchase)
        response = authenticated_client_client.get("/api/v1/finance/refunds/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        assert "amount" in response.data[0]

    def test_operator_forbidden(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.get("/api/v1/finance/refunds/")
        assert response.status_code == status.HTTP_403_FORBIDDEN
