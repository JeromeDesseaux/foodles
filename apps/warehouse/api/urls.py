from django.urls import path

from apps.warehouse.api.views import (
    CatalogView,
    DisposeStockView,
    IntakeStockView,
    ListLocationsView,
    ListProductsView,
    ListStockByLocationView,
    MoveStockView,
)

urlpatterns = [
    path("catalog/", CatalogView.as_view(), name="warehouse-catalog"),
    path("products/", ListProductsView.as_view(), name="warehouse-products"),
    path("locations/", ListLocationsView.as_view(), name="warehouse-locations"),
    path("locations/<int:location_id>/stock/", ListStockByLocationView.as_view(), name="warehouse-stock-by-location"),
    path("intake/", IntakeStockView.as_view(), name="warehouse-intake"),
    path("move/", MoveStockView.as_view(), name="warehouse-move"),
    path("dispose/", DisposeStockView.as_view(), name="warehouse-dispose"),
]
