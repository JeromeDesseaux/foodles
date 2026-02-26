from datetime import timedelta
from decimal import Decimal

import factory
from apps.cart.models import Cart, CartItem
from apps.finance.models import Refund
from apps.order.models import Purchase, PurchaseItem
from apps.warehouse.models import Location, Product, StockItem
from django.contrib.auth.models import User
from django.utils import timezone


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"user_{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "testpass123")


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Product

    name = factory.Sequence(lambda n: f"Product {n}")
    sku = factory.Sequence(lambda n: f"SKU-{n:04d}")
    price = Decimal("9.99")


class LocationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Location

    name = factory.Sequence(lambda n: f"Location {n}")
    type = "storage"


class StockItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = StockItem

    product = factory.SubFactory(ProductFactory)
    location = factory.SubFactory(LocationFactory)


class CartFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Cart

    user = factory.SubFactory(UserFactory)
    expires_at = factory.LazyFunction(lambda: timezone.now() + timedelta(minutes=15))


class CartItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CartItem

    cart = factory.SubFactory(CartFactory)
    stock_item = factory.SubFactory(StockItemFactory)


class PurchaseFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Purchase

    cart = factory.SubFactory(CartFactory)
    user = factory.SelfAttribute("cart.user")
    total_amount = Decimal("9.99")
    status = "completed"

    @classmethod
    def _create(cls, model_class, *args, **kwargs):  # type: ignore[no-untyped-def]
        user = kwargs.get("user")
        cart = kwargs.get("cart")

        if user is not None:
            if cart is None or cart.user_id != user.id:
                kwargs["cart"] = CartFactory(user=user)
        elif cart is not None and "user" not in kwargs:
            kwargs["user"] = cart.user

        return super()._create(model_class, *args, **kwargs)


class PurchaseItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PurchaseItem

    purchase = factory.SubFactory(PurchaseFactory)
    stock_item = factory.SubFactory(StockItemFactory)
    unit_price = Decimal("9.99")


class RefundFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Refund

    purchase = factory.SubFactory(PurchaseFactory)
    stock_item = factory.SubFactory(StockItemFactory)
    amount = Decimal("9.99")
    status = "pending"
    processed_at = factory.LazyAttribute(lambda o: timezone.now() if o.status in ("completed", "failed") else None)

    @classmethod
    def _create(cls, model_class, *args, **kwargs):  # type: ignore[no-untyped-def]
        purchase = kwargs.get("purchase")
        stock_item = kwargs.get("stock_item")
        amount = kwargs.get("amount")

        if purchase is not None and stock_item is not None:
            purchase_item, _ = PurchaseItem.objects.get_or_create(
                purchase=purchase,
                stock_item=stock_item,
                defaults={"unit_price": amount or Decimal("9.99")},
            )
            if "amount" not in kwargs:
                kwargs["amount"] = purchase_item.unit_price
        elif purchase is not None and stock_item is None:
            purchase_item = PurchaseItem.objects.filter(purchase=purchase).first()
            if purchase_item is None:
                purchase_item = PurchaseItemFactory(purchase=purchase)
            kwargs["stock_item"] = purchase_item.stock_item
            if "amount" not in kwargs:
                kwargs["amount"] = purchase_item.unit_price

        return super()._create(model_class, *args, **kwargs)
