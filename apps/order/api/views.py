from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsClient
from apps.order.api.serializers import PurchaseItemSerializer, PurchaseSerializer
from apps.order.services import create_purchase, get_purchase_detail, list_purchases


class CreatePurchaseView(APIView):
    """Checkout the client's cart and create a purchase. Client only."""

    permission_classes = [IsClient]

    def post(self, request: Request) -> Response:
        """Convert the active cart into a purchase atomically."""
        try:
            purchase, items = create_purchase(user_id=request.user.pk)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"purchase": PurchaseSerializer(purchase).data, "items": PurchaseItemSerializer(items, many=True).data},
            status=status.HTTP_201_CREATED,
        )


class ListPurchasesView(APIView):
    """List all purchases for the authenticated client. Client only."""

    permission_classes = [IsClient]

    def get(self, request: Request) -> Response:
        """Return the client's purchase history."""
        purchases = list_purchases(user_id=request.user.pk)
        return Response(PurchaseSerializer(purchases, many=True).data)


class PurchaseDetailView(APIView):
    """Return a single purchase with its line items. Client only."""

    permission_classes = [IsClient]

    def get(self, request: Request, purchase_id: int) -> Response:
        """Return the purchase and its items, scoped to the requesting user."""
        try:
            purchase, items = get_purchase_detail(purchase_id=purchase_id, user_id=request.user.pk)
        except ValueError:
            return Response({"error": "Purchase not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(
            {
                "purchase": PurchaseSerializer(purchase).data,
                "items": PurchaseItemSerializer(items, many=True).data,
            }
        )
