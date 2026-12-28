from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import DocumentChunk


class ChunkRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_many(
        self,
        document_id: UUID,
        chunks: list,
    ) -> list[DocumentChunk]:

        db_chunks = []

        for index, chunk in enumerate(chunks):
            db_chunk = DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=chunk.page_content,
                chunk_metadata=chunk.metadata,
            )

            db_chunks.append(db_chunk)

        self.db.add_all(db_chunks)

        await self.db.flush()

        return db_chunks

    async def get_by_document_id(
        self,
        document_id: UUID,
    ) -> list[DocumentChunk]:

        result = await self.db.execute(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )

        return list(result.scalars().all())