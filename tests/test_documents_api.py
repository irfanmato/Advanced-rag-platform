
from pathlib import Path

import pytest

from app.api.v1 import documents as documents_api


SAMPLE_PDF = (
    Path(__file__).parent
    / "Magic_Mato_Offer_Letter_irfan_AI.pdf"
)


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
    assert data["total_pages"] == 0
    assert data["file_size"] == 0
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_list_documents_api(client):

    response = await client.get("/api/v1/documents/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_upload_valid_pdf(client, tmp_path, monkeypatch):

    monkeypatch.setattr(
        documents_api,
        "UPLOAD_DIR",
        tmp_path,
    )

    pdf_content = SAMPLE_PDF.read_bytes()

    response = await client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "test_offer_letter.pdf",
                pdf_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "test_offer_letter.pdf"
    assert data["total_pages"] > 0
    assert data["file_size"] == len(pdf_content)
    assert data["content_hash"] is not None
    assert data["document_id"] is not None
    assert data["message"] == "PDF uploaded and processed successfully"
    assert len(data["extracted_text"]) > 0


@pytest.mark.asyncio
async def test_upload_duplicate_pdf(client, tmp_path, monkeypatch):

    monkeypatch.setattr(
        documents_api,
        "UPLOAD_DIR",
        tmp_path,
    )

    pdf_content = SAMPLE_PDF.read_bytes()

    files = {
        "file": (
            "test_offer_letter.pdf",
            pdf_content,
            "application/pdf",
        )
    }

    first_response = await client.post(
        "/api/v1/documents/upload",
        files=files,
    )

    assert first_response.status_code == 201

    second_response = await client.post(
        "/api/v1/documents/upload",
        files=files,
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "This document has already been uploaded"
    )


@pytest.mark.asyncio
async def test_upload_invalid_pdf(client, tmp_path, monkeypatch):

    monkeypatch.setattr(
        documents_api,
        "UPLOAD_DIR",
        tmp_path,
    )

    invalid_pdf = b"This is not a valid PDF file"

    response = await client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "invalid.pdf",
                invalid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Invalid or corrupted PDF file"
    )


@pytest.mark.asyncio
async def test_upload_file_exceeding_size_limit(client):

    large_file = b"x" * (10 * 1024 * 1024 + 1)

    response = await client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "large.pdf",
                large_file,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413

    assert response.json()["detail"] == (
        "File size exceeds 10 MB limit"
    )
