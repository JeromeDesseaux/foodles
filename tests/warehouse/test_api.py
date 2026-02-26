import pytest
from rest_framework import status

from tests.factories import LocationFactory, ProductFactory, StockItemFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestListProductsAPI:
    def test_operator_can_list_products(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        ProductFactory.create_batch(2)
        response = authenticated_operator_client.get("/api/v1/warehouse/products/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_client_forbidden(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_client_client.get("/api/v1/warehouse/products/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_rejected(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.get("/api/v1/warehouse/products/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.integration
@pytest.mark.django_db
class TestListLocationsAPI:
    def test_operator_can_list_locations(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        LocationFactory.create_batch(3)
        response = authenticated_operator_client.get("/api/v1/warehouse/locations/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 3

    def test_client_forbidden(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_client_client.get("/api/v1/warehouse/locations/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.integration
@pytest.mark.django_db
class TestListStockByLocationAPI:
    def test_operator_can_list_stock(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        location = LocationFactory()
        StockItemFactory.create_batch(2, location=location)
        response = authenticated_operator_client.get(f"/api/v1/warehouse/locations/{location.pk}/stock/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2


@pytest.mark.integration
@pytest.mark.django_db
class TestIntakeStockAPI:
    def test_operator_can_intake(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        product = ProductFactory()
        location = LocationFactory()
        response = authenticated_operator_client.post(
            "/api/v1/warehouse/intake/",
            {"product_id": product.pk, "location_id": location.pk},
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["product_id"] == product.pk

    def test_client_forbidden(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_client_client.post("/api/v1/warehouse/intake/", {"product_id": 1, "location_id": 1})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_rejected(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.post("/api/v1/warehouse/intake/", {"product_id": 1, "location_id": 1})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_missing_fields_rejected(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_operator_client.post("/api/v1/warehouse/intake/", {})
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.integration
@pytest.mark.django_db
class TestMoveStockAPI:
    def test_operator_can_move(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        location_a = LocationFactory()
        location_b = LocationFactory()
        stock_item = StockItemFactory(location=location_a)
        response = authenticated_operator_client.post(
            "/api/v1/warehouse/move/",
            {"stock_item_id": stock_item.pk, "to_location_id": location_b.pk},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["location_id"] == location_b.pk

    def test_move_to_same_location_rejected(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        location = LocationFactory()
        stock_item = StockItemFactory(location=location)
        response = authenticated_operator_client.post(
            "/api/v1/warehouse/move/",
            {"stock_item_id": stock_item.pk, "to_location_id": location.pk},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.integration
@pytest.mark.django_db
class TestDisposeStockAPI:
    def test_operator_can_dispose(self, authenticated_operator_client) -> None:  # type: ignore[no-untyped-def]
        stock_item = StockItemFactory()
        response = authenticated_operator_client.post(
            "/api/v1/warehouse/dispose/",
            {"stock_item_id": stock_item.pk},
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_client_forbidden(self, authenticated_client_client) -> None:  # type: ignore[no-untyped-def]
        response = authenticated_client_client.post("/api/v1/warehouse/dispose/", {"stock_item_id": 1})
        assert response.status_code == status.HTTP_403_FORBIDDEN
