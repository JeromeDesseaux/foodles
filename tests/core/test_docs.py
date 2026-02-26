import pytest
from rest_framework import status


@pytest.mark.integration
@pytest.mark.django_db
class TestApiDocs:
    def test_schema_is_public(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.get("/api/schema/")
        assert response.status_code == status.HTTP_200_OK

    def test_docs_page_is_public(self, api_client) -> None:  # type: ignore[no-untyped-def]
        response = api_client.get("/api/docs/")
        assert response.status_code == status.HTTP_200_OK
