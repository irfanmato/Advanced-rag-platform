
import pytest

from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.db.base import Base
from app.models.document import Document
from app.repositories.document_repository import DocumentRepository


@pytest.mark.asyncio
async def test_create_document():

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    TestSession = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with TestSession() as db:

        repository = DocumentRepository(db)

        document = await repository.create(
            filename="test.pdf",
            content_hash="abc123",
        )

        assert document.filename == "test.pdf"
        assert document.content_hash == "abc123"
        assert document.status == "pending"
        assert document.id is not None

    await engine.dispose()
@pytest.mark.asyncio
async def test_get_document_by_id():

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    TestSession = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with TestSession() as db:
        repository = DocumentRepository(db)

        created = await repository.create(
            filename="company.pdf",
            content_hash="hash001",
        )

        document = await repository.get_by_id(created.id)

        assert document is not None
        assert document.filename == "company.pdf"
        assert document.id == created.id

    await engine.dispose()


@pytest.mark.asyncio
async def test_get_all_documents():

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    TestSession = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with TestSession() as db:
        repository = DocumentRepository(db)

        await repository.create("first.pdf", "hash001")
        await repository.create("second.pdf", "hash002")

        documents = await repository.get_all()

        assert len(documents) == 2

    await engine.dispose()




