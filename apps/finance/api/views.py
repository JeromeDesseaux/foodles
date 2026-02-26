from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsClient
from apps.finance.api.serializers import RefundSerializer, RequestRefundInputSerializer
from apps.finance.services import list_refunds, request_refund


class RequestRefundView(APIView):
    """Submit a refund request for a purchased stock item. Client only."""

    permission_classes = [IsClient]

    def post(self, request: Request) -> Response:
        """Validate the request and dispatch async refund processing."""
        serializer = RequestRefundInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refund = request_refund(
                user_id=request.user.pk,
                purchase_id=serializer.validated_data["purchase_id"],
                stock_item_id=serializer.validated_data["stock_item_id"],
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(RefundSerializer(refund).data, status=status.HTTP_201_CREATED)


class ListRefundsView(APIView):
    """List all refund requests for the authenticated client. Client only."""

    permission_classes = [IsClient]

    def get(self, request: Request) -> Response:
        """Return the client's refund history."""
        refunds = list_refunds(user_id=request.user.pk)
        return Response(RefundSerializer(refunds, many=True).data)
