from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cart.api.serializers import (
    AddToCartInputSerializer,
    CartItemSerializer,
    CartSerializer,
    RemoveFromCartInputSerializer,
)
from apps.cart.services import add_to_cart, remove_from_cart, view_cart
from apps.core.permissions import IsClient


class ViewCartView(APIView):
    """Return the client's active cart and its reserved items."""

    permission_classes = [IsClient]

    def get(self, request: Request) -> Response:
        """Return cart details and items, or null if no active cart."""
        cart, items = view_cart(request.user.pk)
        if cart is None:
            return Response({"cart": None, "items": []})
        return Response(
            {
                "cart": CartSerializer(cart).data,
                "items": CartItemSerializer(items, many=True).data,
            }
        )


class AddToCartView(APIView):
    """Reserve a stock item in the client's cart. Client only."""

    permission_classes = [IsClient]

    def post(self, request: Request) -> Response:
        """Add a stock item to the cart."""
        serializer = AddToCartInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            cart, cart_item = add_to_cart(
                user_id=request.user.pk,
                stock_item_id=serializer.validated_data["stock_item_id"],
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"cart": CartSerializer(cart).data, "item": CartItemSerializer(cart_item).data},
            status=status.HTTP_201_CREATED,
        )


class RemoveFromCartView(APIView):
    """Release a reserved stock item from the client's cart. Client only."""

    permission_classes = [IsClient]

    def post(self, request: Request) -> Response:
        """Remove the stock item reservation from the active cart."""
        serializer = RemoveFromCartInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            remove_from_cart(
                user_id=request.user.pk,
                stock_item_id=serializer.validated_data["stock_item_id"],
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)
