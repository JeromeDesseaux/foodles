from rest_framework import serializers


class ProductSerializer(serializers.Serializer):
    """Read-only representation of a catalog product."""

    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    sku = serializers.CharField(read_only=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)


class LocationSerializer(serializers.Serializer):
    """Read-only representation of a warehouse or website location."""

    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    type = serializers.CharField(read_only=True)


class StockItemSerializer(serializers.Serializer):
    """Read-only representation of an individual stock unit."""

    id = serializers.IntegerField(read_only=True)
    product_id = serializers.IntegerField(read_only=True)
    location_id = serializers.IntegerField(read_only=True)


class CatalogItemSerializer(serializers.Serializer):
    """A stock item available for purchase, with product details."""

    id = serializers.IntegerField(read_only=True)
    product = ProductSerializer(read_only=True)
    location_id = serializers.IntegerField(read_only=True)


class IntakeStockInputSerializer(serializers.Serializer):
    """Input for registering a new stock unit into the warehouse."""

    product_id = serializers.IntegerField()
    location_id = serializers.IntegerField()


class MoveStockInputSerializer(serializers.Serializer):
    """Input for moving a stock item to another location."""

    stock_item_id = serializers.IntegerField()
    to_location_id = serializers.IntegerField()


class DisposeStockInputSerializer(serializers.Serializer):
    """Input for disposing of a stock item."""

    stock_item_id = serializers.IntegerField()
