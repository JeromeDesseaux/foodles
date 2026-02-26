"""External refund API gateway.

Isolated as a class to facilitate testing with mocks and potential
retry/circuit-breaker patterns.
"""

import logging
from decimal import Decimal

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class HttpRefundGateway:
    """Calls the external refund API via HTTP POST.

    The external API takes up to 2 minutes to respond, so a generous
    timeout is used. This gateway is intended to run inside a Celery
    worker task, never in the request/response cycle.
    """

    def process_refund(self, amount: Decimal, client_id: int) -> bool:
        """POST {amount, client_id} to the external refund service."""
        url: str = settings.REFUND_API_URL
        payload = {"amount": float(amount), "client_id": client_id}
        try:
            response = requests.post(url, json=payload, timeout=180)
            response.raise_for_status()
            return True
        except requests.RequestException:
            logger.exception("External refund API call failed for client_id=%s amount=%s", client_id, amount)
            return False
