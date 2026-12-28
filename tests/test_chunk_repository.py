
import pytest
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.db.base import Base
from app.models.document import Document, DocumentChunk
from app.repositories.chunk_repository import ChunkRepository


@pytest.mark.asyncio
async def test_create_and_get_chunks():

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

        document = Document(
            filename="test.pdf",
            content_hash="chunk_hash_001",
            total_pages=2,
            file_size=50000,
        )

        db.add(document)
        await db.flush()

        chunks = [
            DocumentChunk(
                document_id=document.id,
                chunk_index=0,
                content="This is the first chunk.",
                chunk_metadata={"page": 1},
            ),
            DocumentChunk(
                document_id=document.id,
                chunk_index=1,
                content="This is the second chunk.",
                chunk_metadata={"page": 2},
            ),
        ]

        db.add_all(chunks)
        await db.commit()

        repository = ChunkRepository(db)

        result = await repository.get_by_document_id(
            document.id
        )

        assert len(result) == 2
        assert result[0].chunk_index == 0
        assert result[1].chunk_index == 1
        assert result[0].content == "This is the first chunk."
        assert result[1].content == "This is the second chunk."

    await engine.dispose()
