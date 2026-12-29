
from pathlib import Path
from uuid import UUID, uuid4

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate, DocumentResponse
from app.services.chunking_service import split_documents
from app.services.embedding_service import generate_embeddings
from app.services.pdf_processor import (
    extract_pdf_metadata,
    extract_pdf_text,
    validate_pdf,
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_document(
    payload: DocumentCreate,
    db: AsyncSession = Depends(get_db),
):
    repository = DocumentRepository(db)

    try:
        return await repository.create(
            filename=payload.filename,
            content_hash=payload.content_hash,
            total_pages=0,
            file_size=0,
        )
    except IntegrityError as exc:
        await db.rollback()

        raise HTTPException(
            status_code=409,
            detail=str(exc.orig),
        ) from exc


@router.get("/", response_model=list[DocumentResponse])
async def list_documents(
    db: AsyncSession = Depends(get_db),
):
    repository = DocumentRepository(db)
    return await repository.get_all()


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    repository = DocumentRepository(db)
    document = await repository.get_by_id(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    # Step 1: Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed",
        )

    # Step 2: Validate file size
    file_size = 0

    while chunk := await file.read(1024 * 1024):
        file_size += len(chunk)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds 10 MB limit",
            )

    await file.seek(0)

    # Step 3: Save PDF asynchronously
    file_path = UPLOAD_DIR / (
        f"{uuid4().hex}_{Path(file.filename).name}"
    )

    try:
        async with aiofiles.open(file_path, "wb") as buffer:
            while content := await file.read(1024 * 1024):
                await buffer.write(content)

    except OSError as exc:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to save uploaded PDF",
        ) from exc

    # Step 4: Validate PDF
    try:
        validate_pdf(str(file_path))

    except (ValueError, FileNotFoundError):
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted PDF file",
        )

    # Step 5: Extract metadata
    metadata = extract_pdf_metadata(str(file_path))
    content_hash = metadata["content_hash"]

    repository = DocumentRepository(db)

    # Step 6: Check duplicate document
    existing_document = await repository.get_by_hash(content_hash)

    if existing_document:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=409,
            detail="This document has already been uploaded",
        )

    # Step 7: Extract and chunk PDF
    try:
        documents = extract_pdf_text(str(file_path))
        chunks = split_documents(documents)
        # Step 7.1: Generate embeddings for all chunks
        chunk_texts = [
            chunk.page_content
            for chunk in chunks
        ]

        embeddings = generate_embeddings(chunk_texts)

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding count does not match chunk count")

        extracted_text = "\n".join(
            document.page_content
            for document in documents
        )

    except Exception as exc:
        # Cleanup is required for any PDF parsing or chunking failure.
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to extract or chunk PDF text",
        ) from exc

    # Step 8: Save document and chunks in one transaction
    try:
        document = await repository.create(
            filename=file.filename,
            content_hash=content_hash,
            total_pages=metadata["total_pages"],
            file_size=metadata["file_size"],
            commit=False,
        )

        chunk_repository = ChunkRepository(db)

        await chunk_repository.create_many(
            document_id=document.id,
            chunks=chunks,
            embeddings=embeddings,
        )

        await db.commit()
        await db.refresh(document)

    except SQLAlchemyError as exc:
        await db.rollback()
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to save document chunks",
        ) from exc

    # Step 9: Return response
    return {
        "document_id": str(document.id),
        "filename": file.filename,
        "total_pages": metadata["total_pages"],
        "file_size": metadata["file_size"],
        "content_hash": metadata["content_hash"],
        "extracted_text": extracted_text,
        "message": "PDF uploaded and processed successfully",
        "total_chunks": len(chunks),
        "chunk_preview": chunks[0].page_content[:300] if chunks else "",
    }
