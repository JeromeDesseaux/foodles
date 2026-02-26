"""Warehouse stock operations.

Uses Django ORM directly for simplicity. In a larger codebase, a repository
pattern would decouple domain logic from persistence, allowing independent
testing and easier migration to alternative storage backends.
"""

from django.db import transaction

from apps.warehouse.models import Location, Movement, Product, StockItem


def list_products() -> list[Product]:
    """Return all products in the catalog."""
    return list(Product.objects.all())


def list_locations() -> list[Location]:
    """Return all warehouse and website locations."""
    return list(Location.objects.all())


def list_available_stock() -> list[StockItem]:
    """Return stock items on website locations that are not reserved in any cart."""
    return list(
        StockItem.objects.filter(
            location__type=Location.LocationType.WEBSITE,
            cart_item__isnull=True,
        ).select_related("product", "location")
    )


def list_stock_by_location(location_id: int) -> list[StockItem]:
    """Return all stock items currently at a given location."""
    return list(StockItem.objects.filter(location_id=location_id))


def intake_stock(product_id: int, location_id: int, user_id: int) -> StockItem:
    """Register a new physical unit. Creates StockItem + intake Movement atomically."""
    with transaction.atomic():
        stock_item = StockItem.objects.create(product_id=product_id, location_id=location_id)
        Movement.objects.create(
            stock_item=stock_item,
            from_location=None,
            to_location_id=location_id,
            moved_by_id=user_id,
        )
        return stock_item


def move_stock(stock_item_id: int, to_location_id: int, user_id: int) -> StockItem:
    """Relocate a stock item. Uses SELECT FOR UPDATE to prevent concurrent moves."""
    with transaction.atomic():
        try:
            stock_item = StockItem.objects.select_for_update().get(pk=stock_item_id)
        except StockItem.DoesNotExist:
            raise ValueError("Stock item not found") from None
        if stock_item.location_id == to_location_id:
            raise ValueError("Cannot move stock item to its current location")
        from_location_id = stock_item.location_id
        stock_item.location_id = to_location_id
        stock_item.save(update_fields=["location_id"])
        Movement.objects.create(
            stock_item=stock_item,
            from_location_id=from_location_id,
            to_location_id=to_location_id,
            moved_by_id=user_id,
        )
        return stock_item


def dispose_stock(stock_item_id: int, user_id: int) -> None:
    """Remove a stock item permanently. Logs disposal Movement (to=None) then deletes."""
    with transaction.atomic():
        try:
            stock_item = StockItem.objects.select_for_update().get(pk=stock_item_id)
        except StockItem.DoesNotExist:
            raise ValueError("Stock item not found") from None
        Movement.objects.create(
            stock_item=stock_item,
            from_location_id=stock_item.location_id,
            to_location=None,
            moved_by_id=user_id,
        )
        stock_item.delete()
