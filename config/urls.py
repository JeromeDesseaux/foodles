from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/auth/", include("rest_framework.urls")),
    path("api/v1/warehouse/", include("apps.warehouse.api.urls")),
    path("api/v1/cart/", include("apps.cart.api.urls")),
    path("api/v1/orders/", include("apps.order.api.urls")),
    path("api/v1/finance/", include("apps.finance.api.urls")),
]
