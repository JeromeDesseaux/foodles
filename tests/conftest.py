import pytest
from rest_framework.test import APIClient

from tests.factories import UserFactory


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def operator_user(db):  # type: ignore[no-untyped-def]
    from django.contrib.auth.models import Group

    group, _ = Group.objects.get_or_create(name="Operator")
    user = UserFactory(username="test_operator")
    user.groups.add(group)
    return user


@pytest.fixture
def client_user(db):  # type: ignore[no-untyped-def]
    from django.contrib.auth.models import Group

    group, _ = Group.objects.get_or_create(name="Client")
    user = UserFactory(username="test_client")
    user.groups.add(group)
    return user


@pytest.fixture
def authenticated_operator_client(api_client, operator_user):  # type: ignore[no-untyped-def]
    from rest_framework.authtoken.models import Token

    token, _ = Token.objects.get_or_create(user=operator_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return api_client


@pytest.fixture
def authenticated_client_client(api_client, client_user):  # type: ignore[no-untyped-def]
    from rest_framework.authtoken.models import Token

    token, _ = Token.objects.get_or_create(user=client_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return api_client
