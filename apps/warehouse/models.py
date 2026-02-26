from django.db import models


class Product(models.Model):
    """A catalog product with a unique SKU."""

    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=50, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "warehouse"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="product_price_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.sku})"


class Location(models.Model):
    """A warehouse storage area or the e-commerce website."""

    class LocationType(models.TextChoices):
        STORAGE = "storage", "Storage"
        WEBSITE = "website", "Website"

    name = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=LocationType.choices)

    class Meta:
        app_label = "warehouse"

    def __str__(self) -> str:
        return self.name


class StockItem(models.Model):
    """One physical unit of a product at a location."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stock_items")
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="stock_items")

    class Meta:
        app_label = "warehouse"

    def __str__(self) -> str:
        return f"{self.product} @ {self.location}"


class Movement(models.Model):
    """Append-only stock movement ledger.

    Locations use PROTECT to enforce the immutability rule: a location
    referenced in the audit trail cannot be deleted.
    """

    stock_item = models.ForeignKey(
        StockItem, on_delete=models.SET_NULL, null=True, blank=True, related_name="movements"
    )
    from_location = models.ForeignKey(
        Location, on_delete=models.PROTECT, null=True, blank=True, related_name="movements_from"
    )
    to_location = models.ForeignKey(
        Location, on_delete=models.PROTECT, null=True, blank=True, related_name="movements_to"
    )
    moved_by = models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="movements")
    moved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "warehouse"
        ordering = ["-moved_at"]
        constraints = [
            models.CheckConstraint(
                condition=~(models.Q(from_location__isnull=True) & models.Q(to_location__isnull=True)),
                name="movement_has_source_or_destination",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(from_location__isnull=True)
                    | models.Q(to_location__isnull=True)
                    | ~models.Q(from_location=models.F("to_location"))
                ),
                name="movement_locations_differ_when_both_present",
            ),
        ]

    def __str__(self) -> str:
        return f"Movement {self.id}: {self.from_location} → {self.to_location}"
