from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from apps.finance.models import Refund
from apps.finance.services import list_refunds, process_refund, request_refund

from tests.factories import PurchaseFactory, PurchaseItemFactory, RefundFactory, StockItemFactory, UserFactory


@pytest.mark.integration
@pytest.mark.django_db
class TestRequestRefund:
    def test_request_refund_success(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        stock_item = StockItemFactory()
        PurchaseItemFactory(purchase=purchase, stock_item=stock_item, unit_price=Decimal("12.90"))
        refund = request_refund(user.pk, purchase.pk, stock_item.pk, dispatch_task=False)
        assert refund.purchase_id == purchase.pk
        assert refund.stock_item_id == stock_item.pk
        assert refund.amount == Decimal("12.90")
        assert refund.status == "pending"

    def test_request_refund_purchase_not_found(self) -> None:
        user = UserFactory()
        with pytest.raises(ValueError, match="not found"):
            request_refund(user.pk, 9999, 1, dispatch_task=False)

    def test_request_refund_item_not_in_purchase(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        stock_item = StockItemFactory()
        # stock_item NOT added to purchase
        with pytest.raises(ValueError, match="not in this purchase"):
            request_refund(user.pk, purchase.pk, stock_item.pk, dispatch_task=False)

    def test_request_refund_duplicate_rejected(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        stock_item = StockItemFactory()
        PurchaseItemFactory(purchase=purchase, stock_item=stock_item)
        request_refund(user.pk, purchase.pk, stock_item.pk, dispatch_task=False)
        with pytest.raises(ValueError, match="already requested"):
            request_refund(user.pk, purchase.pk, stock_item.pk, dispatch_task=False)


@pytest.mark.integration
@pytest.mark.django_db
class TestProcessRefund:
    def test_process_refund_completes(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        refund = RefundFactory(status="pending", purchase=purchase)
        gateway = MagicMock()
        gateway.process_refund.return_value = True
        process_refund(refund.pk, gateway=gateway)
        updated = Refund.objects.get(pk=refund.pk)
        assert updated.status == "completed"
        assert updated.processed_at is not None
        gateway.process_refund.assert_called_once_with(amount=refund.amount, client_id=user.pk)

    def test_process_refund_fails_on_gateway_failure(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        refund = RefundFactory(status="pending", purchase=purchase)
        gateway = MagicMock()
        gateway.process_refund.return_value = False
        process_refund(refund.pk, gateway=gateway)
        updated = Refund.objects.get(pk=refund.pk)
        assert updated.status == "failed"

    def test_process_refund_skips_non_pending(self) -> None:
        refund = RefundFactory(status="completed")
        gateway = MagicMock()
        process_refund(refund.pk, gateway=gateway)
        updated = Refund.objects.get(pk=refund.pk)
        assert updated.status == "completed"
        gateway.process_refund.assert_not_called()


@pytest.mark.integration
@pytest.mark.django_db
class TestListRefunds:
    def test_list_refunds_by_user(self) -> None:
        user = UserFactory()
        purchase = PurchaseFactory(user=user)
        RefundFactory.create_batch(2, purchase=purchase)
        result = list_refunds(user.pk)
        assert len(result) == 2
