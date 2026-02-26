from django.contrib import admin

from apps.warehouse.models import (
    Location,
    Movement,
    Product,
    StockItem,
)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "name", "sku", "price")
    search_fields = ("name", "sku")


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "name", "type")
    list_filter = ("type",)


@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "product", "location")
    list_filter = ("location", "product")


@admin.register(Movement)
class MovementAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "stock_item", "from_location", "to_location", "moved_by", "moved_at")
    list_filter = ("from_location", "to_location")
    readonly_fields = ("stock_item", "from_location", "to_location", "moved_by", "moved_at")
