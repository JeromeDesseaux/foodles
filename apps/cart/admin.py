from django.contrib import admin

from apps.cart.models import Cart, CartItem


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "user", "created_at", "expires_at")
    list_filter = ("created_at",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "cart", "stock_item")
