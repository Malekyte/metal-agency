import httpx

from core.config import get_settings


def get_paperless_client() -> httpx.Client:

    settings = get_settings()

    return httpx.Client(
        base_url=settings.paperless_url.rstrip("/"),
        headers={
            "Authorization": (
                f"Token {settings.paperless_token.get_secret_value()}"
            ),
            "Accept": "application/json; version=10",
        },
        timeout=httpx.Timeout(
            30.0,
            connect=10.0,
        ),
    )


def get_document(document_id: int) -> dict:

    with get_paperless_client() as client:

        response = client.get(
            f"/api/documents/{document_id}/"
        )

        response.raise_for_status()

        return response.json()


def search_documents(
    query: str,
    limit: int,
) -> dict:

    with get_paperless_client() as client:

        response = client.get(
            "/api/documents/",
            params={
                "query": query,
                "page_size": limit,
            },
        )

        response.raise_for_status()

        return response.json()
