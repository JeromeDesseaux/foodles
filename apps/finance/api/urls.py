from django.urls import path

from apps.finance.api.views import ListRefundsView, RequestRefundView

urlpatterns = [
    path("refund/", RequestRefundView.as_view(), name="finance-refund"),
    path("refunds/", ListRefundsView.as_view(), name="finance-refunds"),
]
