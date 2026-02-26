from django.urls import path

from apps.cart.api.views import AddToCartView, RemoveFromCartView, ViewCartView

urlpatterns = [
    path("", ViewCartView.as_view(), name="cart-view"),
    path("add/", AddToCartView.as_view(), name="cart-add"),
    path("remove/", RemoveFromCartView.as_view(), name="cart-remove"),
]
