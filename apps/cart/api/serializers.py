from rest_framework import serializers


class CartItemSerializer(serializers.Serializer):
    """Read-only representation of a reserved stock item in a cart."""

    id = serializers.IntegerField(read_only=True)
    cart_id = serializers.IntegerField(read_only=True)
    stock_item_id = serializers.IntegerField(read_only=True)


class CartSerializer(serializers.Serializer):
    """Read-only representation of a shopping cart with its items."""

    id = serializers.IntegerField(read_only=True)
    user_id = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True)
    items = CartItemSerializer(many=True, read_only=True)


class AddToCartInputSerializer(serializers.Serializer):
    """Input for reserving a stock item in the cart."""

    stock_item_id = serializers.IntegerField()


class RemoveFromCartInputSerializer(serializers.Serializer):
    """Input for releasing a stock item from the cart."""

    stock_item_id = serializers.IntegerField()
