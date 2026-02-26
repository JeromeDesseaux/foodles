from django.urls import path

from apps.order.api.views import CreatePurchaseView, ListPurchasesView, PurchaseDetailView

urlpatterns = [
    path("purchase/", CreatePurchaseView.as_view(), name="order-purchase"),
    path("", ListPurchasesView.as_view(), name="order-list"),
    path("<int:purchase_id>/", PurchaseDetailView.as_view(), name="order-detail"),
]
