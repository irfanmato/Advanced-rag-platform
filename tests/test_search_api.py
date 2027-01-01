from uuid import uuid4

import pytest

from app.api.v1 import search as search_api


@pytest.mark.asyncio
async def test_search_documents_success(client, monkeypatch):
    document_id = uuid4()
    chunk_id = uuid4()

    async def mock_search_similar_chunks(db, query, top_k):
        return [
            {
                "id": chunk_id,
                "document_id": document_id,
                "chunk_index": 0,
                "content": "Application for shop allotment at Ghoda Chowk.",
                "cosine_distance": 0.15,
            }
        ]

    monkeypatch.setattr(
        search_api,
        "search_similar_chunks",
        mock_search_similar_chunks,
    )

    response = await client.get(
        "/api/v1/search/",
        params={
            "query": "Ghoda Chowk shop allotment",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["query"] == "Ghoda Chowk shop allotment"
    assert data["total_results"] == 1
    assert len(data["results"]) == 1
    assert data["results"][0]["chunk_index"] == 0
    assert data["results"][0]["cosine_distance"] == 0.15


@pytest.mark.asyncio
async def test_search_rejects_short_query(client):
    response = await client.get(
        "/api/v1/search/",
        params={"query": "a"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_search_rejects_invalid_top_k(client):
    response = await client.get(
        "/api/v1/search/",
        params={
            "query": "Ghoda Chowk",
            "top_k": 0,
        },
    )

    assert response.status_code == 422
