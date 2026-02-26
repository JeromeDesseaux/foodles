from django.contrib import admin

from apps.finance.models import Refund


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "purchase", "stock_item", "amount", "status", "requested_at", "processed_at")
    list_filter = ("status",)
    readonly_fields = ("requested_at",)
