from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsClient, IsOperator
from apps.warehouse.api.serializers import (
    CatalogItemSerializer,
    DisposeStockInputSerializer,
    IntakeStockInputSerializer,
    LocationSerializer,
    MoveStockInputSerializer,
    ProductSerializer,
    StockItemSerializer,
)
from apps.warehouse.services import (
    dispose_stock,
    intake_stock,
    list_available_stock,
    list_locations,
    list_products,
    list_stock_by_location,
    move_stock,
)


class ListProductsView(APIView):
    """List all products in the catalog. Operator only."""

    permission_classes = [IsOperator]

    def get(self, request: Request) -> Response:
        """Return all products."""
        products = list_products()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)


class ListLocationsView(APIView):
    """List all warehouse and website locations (cached 5 min). Operator only."""

    permission_classes = [IsOperator]

    @method_decorator(cache_page(300, key_prefix="locations"))
    def get(self, request: Request) -> Response:
        """Return all locations."""
        locations = list_locations()
        serializer = LocationSerializer(locations, many=True)
        return Response(serializer.data)


class ListStockByLocationView(APIView):
    """List all stock items at a given location. Operator only."""

    permission_classes = [IsOperator]

    def get(self, request: Request, location_id: int) -> Response:
        """Return stock items at the specified location."""
        items = list_stock_by_location(location_id)
        serializer = StockItemSerializer(items, many=True)
        return Response(serializer.data)


class CatalogView(APIView):
    """List products available for purchase on the website. Client only."""

    permission_classes = [IsClient]

    def get(self, request: Request) -> Response:
        """Return available stock items with product details."""
        items = list_available_stock()
        serializer = CatalogItemSerializer(items, many=True)
        return Response(serializer.data)


class IntakeStockView(APIView):
    """Register a new physical unit into the warehouse. Operator only."""

    permission_classes = [IsOperator]

    def post(self, request: Request) -> Response:
        """Create a stock item and log the intake movement."""
        serializer = IntakeStockInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            stock_item = intake_stock(
                product_id=serializer.validated_data["product_id"],
                location_id=serializer.validated_data["location_id"],
                user_id=request.user.pk,
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(StockItemSerializer(stock_item).data, status=status.HTTP_201_CREATED)


class MoveStockView(APIView):
    """Move a stock item between locations. Operator only."""

    permission_classes = [IsOperator]

    def post(self, request: Request) -> Response:
        """Relocate a stock item and log the movement."""
        serializer = MoveStockInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            stock_item = move_stock(
                stock_item_id=serializer.validated_data["stock_item_id"],
                to_location_id=serializer.validated_data["to_location_id"],
                user_id=request.user.pk,
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(StockItemSerializer(stock_item).data, status=status.HTTP_200_OK)


class DisposeStockView(APIView):
    """Remove a stock item from the warehouse permanently. Operator only."""

    permission_classes = [IsOperator]

    def post(self, request: Request) -> Response:
        """Log the disposal movement and delete the stock item."""
        serializer = DisposeStockInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            dispose_stock(
                stock_item_id=serializer.validated_data["stock_item_id"],
                user_id=request.user.pk,
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)
