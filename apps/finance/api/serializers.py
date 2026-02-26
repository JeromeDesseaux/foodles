from rest_framework import serializers


class RefundSerializer(serializers.Serializer):
    """Read-only representation of a refund request."""

    id = serializers.IntegerField(read_only=True)
    purchase_id = serializers.IntegerField(read_only=True)
    stock_item_id = serializers.IntegerField(read_only=True)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    status = serializers.CharField(read_only=True)
    requested_at = serializers.DateTimeField(read_only=True)
    processed_at = serializers.DateTimeField(read_only=True, allow_null=True)


class RequestRefundInputSerializer(serializers.Serializer):
    """Input for submitting a refund request."""

    purchase_id = serializers.IntegerField()
    stock_item_id = serializers.IntegerField()
