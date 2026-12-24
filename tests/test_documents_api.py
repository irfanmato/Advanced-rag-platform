
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_create_document_api(client):

    response = await client.post(
        "/api/v1/documents/",
        json={
            "filename": "company.pdf",
            "content_hash": "test_hash_001",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "company.pdf"
    assert data["content_hash"] == "test_hash_001"
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_list_documents_api(client):

    response = await client.get("/api/v1/documents/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
