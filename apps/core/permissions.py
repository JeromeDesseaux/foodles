from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsOperator(BasePermission):
    """Grants access only to users in the Operator group (warehouse staff)."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Return True if the authenticated user belongs to the Operator group."""
        return bool(
            request.user and request.user.is_authenticated and request.user.groups.filter(name="Operator").exists()
        )


class IsClient(BasePermission):
    """Grants access only to users in the Client group (e-commerce customers)."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Return True if the authenticated user belongs to the Client group."""
        return bool(
            request.user and request.user.is_authenticated and request.user.groups.filter(name="Client").exists()
        )
