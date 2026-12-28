from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate, DocumentResponse
from pathlib import Path
from fastapi import UploadFile, File
import shutil
from app.services.pdf_processor import (
    validate_pdf,
    extract_pdf_text,
    extract_pdf_metadata,
)
from app.services.chunking_service import split_documents
from app.repositories.chunk_repository import ChunkRepository
from uuid import uuid4

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

router = APIRouter(prefix="/documents", tags=["Documents"])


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
        print("DATABASE INTEGRITY ERROR:", repr(exc.orig))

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

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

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

    # Step 3: Create upload directory
    UPLOAD_DIR.mkdir(exist_ok=True)

    # Step 4: Save uploaded PDF
    file_path = UPLOAD_DIR / f"{uuid4().hex}_{Path(file.filename).name}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Step 5: Validate PDF content
    try:
        validate_pdf(str(file_path))

    except (ValueError, FileNotFoundError):
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted PDF file",
        )

    # Generate SHA-256 hash
    # Step 6: Extract PDF metadata
    metadata = extract_pdf_metadata(str(file_path))

    # Get SHA-256 hash from metadata
    content_hash = metadata["content_hash"]

    # Initialize repository
    repository = DocumentRepository(db)

    # Check duplicate document
    existing_document = await repository.get_by_hash(content_hash)

    if existing_document:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=409,
            detail="This document has already been uploaded",
        )
    try:
        # Step 1: Extract PDF pages
        documents = extract_pdf_text(str(file_path))

        # Step 2: Split documents into chunks
        chunks = split_documents(documents)

        # Step 3: Combine extracted text
        extracted_text = "\n".join(
            document.page_content
            for document in documents
        )

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to extract or chunk PDF text",
        )
    # Save document without committing
    document = await repository.create(
        filename=file.filename,
        content_hash=content_hash,
        total_pages=metadata["total_pages"],
        file_size=metadata["file_size"],
        commit=False,
    )

    try:
        chunk_repository = ChunkRepository(db)

        await chunk_repository.create_many(
            document_id=document.id,
            chunks=chunks,
        )

        await db.commit()
        await db.refresh(document)

    except Exception:
        await db.rollback()
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to save document chunks",
        )

    # Step 7: Return response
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