import logging

import httpx

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from services.paperless import (
    get_paperless_client,
    get_document,
    search_documents,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

logger = logging.getLogger(__name__)


def handle_paperless_error(exc: httpx.HTTPError):

    if isinstance(exc, httpx.HTTPStatusError):

        if exc.response.status_code == 404:

            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

    logger.error(
        "Paperless request failed: %s",
        type(exc).__name__,
    )

    raise HTTPException(
        status_code=502,
        detail="Paperless service unavailable",
    )


@router.get("/search")
def document_search(
    q: str = Query(..., min_length=1, max_length=500),
    limit: int = Query(10, ge=1, le=50),
):

    try:

        data = search_documents(q, limit)

    except httpx.HTTPError as exc:

        handle_paperless_error(exc)

    return {
        "query": q,
        "count": data.get("count", 0),
        "results": [
            {
                "id": item.get("id"),
                "title": item.get("title"),
                "created": item.get("created"),
                "document_type": item.get("document_type"),
                "correspondent": item.get("correspondent"),
                "tags": item.get("tags"),
                "search_hit": item.get("__search_hit__"),
            }
            for item in data.get("results", [])
        ],
    }


@router.get("/{document_id}")
def document_details(document_id: int):

    try:

        data = get_document(document_id)

    except httpx.HTTPError as exc:

        handle_paperless_error(exc)

    fields = (
        "id",
        "title",
        "created",
        "content",
        "document_type",
        "correspondent",
        "tags",
        "archive_serial_number",
        "original_file_name",
    )

    return {
        field: data.get(field)
        for field in fields
    }


@router.get("/{document_id}/download")
def document_download(document_id: int):

    client = get_paperless_client()
    response = None

    try:

        request = client.build_request(
            "GET",
            f"/api/documents/{document_id}/download/",
        )

        response = client.send(
            request,
            stream=True,
        )

        response.raise_for_status()

    except httpx.HTTPError as exc:

        if response is not None:
            response.close()

        client.close()

        handle_paperless_error(exc)

    def stream_content():

        try:

            yield from response.iter_bytes()

        finally:

            try:
                response.close()
            finally:
                client.close()

    headers = {}

    if "content-disposition" in response.headers:

        headers["Content-Disposition"] = (
            response.headers["content-disposition"]
        )

    return StreamingResponse(
        stream_content(),
        media_type=response.headers.get(
            "content-type",
            "application/octet-stream",
        ),
        headers=headers,
    )
