import pytest
from apps.warehouse.models import Movement, StockItem
from apps.warehouse.services import (
    dispose_stock,
    intake_stock,
    list_locations,
    list_products,
    list_stock_by_location,
    move_stock,
)

from tests.factories import LocationFactory, ProductFactory, StockItemFactory, UserFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestListProducts:
    def test_products_exist_in_db(self) -> None:
        product = ProductFactory(name="Meal Box Classic", sku="MBC-001")
        assert product.pk is not None
        assert product.name == "Meal Box Classic"

    def test_list_all_products(self) -> None:
        ProductFactory.create_batch(3)
        result = list_products()
        assert len(result) == 3


@pytest.mark.integration
@pytest.mark.django_db
class TestListLocations:
    def test_list_all_locations(self) -> None:
        LocationFactory.create_batch(2)
        result = list_locations()
        assert len(result) == 2


@pytest.mark.integration
@pytest.mark.django_db
class TestListStockByLocation:
    def test_list_stock_by_location(self) -> None:
        location = LocationFactory()
        StockItemFactory.create_batch(3, location=location)
        StockItemFactory()  # different location
        result = list_stock_by_location(location.pk)
        assert len(result) == 3


@pytest.mark.integration
@pytest.mark.django_db
class TestIntakeStock:
    def test_intake_creates_item_and_movement(self) -> None:
        product = ProductFactory()
        location = LocationFactory()
        user = UserFactory()
        stock_item = intake_stock(product.pk, location.pk, user.pk)
        assert stock_item.product_id == product.pk
        assert stock_item.location_id == location.pk
        assert StockItem.objects.count() == 1
        movement = Movement.objects.first()
        assert movement is not None
        assert movement.from_location_id is None
        assert movement.to_location_id == location.pk


@pytest.mark.integration
@pytest.mark.django_db
class TestMoveStock:
    def test_move_updates_location_and_creates_movement(self) -> None:
        location_a = LocationFactory(name="A")
        location_b = LocationFactory(name="B")
        stock_item = StockItemFactory(location=location_a)
        user = UserFactory()
        result = move_stock(stock_item.pk, location_b.pk, user.pk)
        assert result.location_id == location_b.pk
        movement = Movement.objects.first()
        assert movement is not None
        assert movement.from_location_id == location_a.pk
        assert movement.to_location_id == location_b.pk

    def test_move_to_same_location_raises(self) -> None:
        location = LocationFactory()
        stock_item = StockItemFactory(location=location)
        user = UserFactory()
        with pytest.raises(ValueError, match="current location"):
            move_stock(stock_item.pk, location.pk, user.pk)

    def test_move_nonexistent_item_raises(self) -> None:
        location = LocationFactory()
        user = UserFactory()
        with pytest.raises(ValueError, match="not found"):
            move_stock(9999, location.pk, user.pk)


@pytest.mark.integration
@pytest.mark.django_db
class TestDisposeStock:
    def test_dispose_deletes_item_and_records_movement(self) -> None:
        location = LocationFactory()
        stock_item = StockItemFactory(location=location)
        user = UserFactory()
        dispose_stock(stock_item.pk, user.pk)
        assert StockItem.objects.count() == 0
        movement = Movement.objects.first()
        assert movement is not None
        assert movement.from_location_id == location.pk
        assert movement.to_location_id is None
        # Movement preserved after stock item deletion (SET_NULL)
        assert movement.stock_item_id is None

    def test_dispose_nonexistent_raises(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="not found"):
            dispose_stock(9999, user.pk)
