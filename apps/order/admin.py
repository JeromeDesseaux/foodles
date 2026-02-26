from django.contrib import admin

from apps.order.models import Purchase, PurchaseItem


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "user", "cart", "total_amount", "status", "purchased_at")
    list_filter = ("status",)


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "purchase", "stock_item", "unit_price")
