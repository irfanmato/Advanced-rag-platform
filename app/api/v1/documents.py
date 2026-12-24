
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate, DocumentResponse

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
