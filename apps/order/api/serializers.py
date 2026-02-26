from rest_framework import serializers


class PurchaseItemSerializer(serializers.Serializer):
    """Read-only representation of a stock unit within a purchase."""

    id = serializers.IntegerField(read_only=True)
    purchase_id = serializers.IntegerField(read_only=True)
    stock_item_id = serializers.IntegerField(read_only=True)
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)


class PurchaseSerializer(serializers.Serializer):
    """Read-only representation of a completed purchase."""

    id = serializers.IntegerField(read_only=True)
    cart_id = serializers.IntegerField(read_only=True)
    user_id = serializers.IntegerField(read_only=True)
    purchased_at = serializers.DateTimeField(read_only=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    status = serializers.CharField(read_only=True)


class PurchaseDetailSerializer(serializers.Serializer):
    """Read-only representation of a purchase including its line items."""

    id = serializers.IntegerField(read_only=True)
    cart_id = serializers.IntegerField(read_only=True)
    user_id = serializers.IntegerField(read_only=True)
    purchased_at = serializers.DateTimeField(read_only=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    status = serializers.CharField(read_only=True)
    items = PurchaseItemSerializer(many=True, read_only=True)
