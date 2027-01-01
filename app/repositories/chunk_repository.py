import math
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import DocumentChunk


class ChunkRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    
    async def create_many(
        self,
        document_id: UUID,
        chunks: list,
        embeddings: list[list[float]] | None = None,
    ) -> list[DocumentChunk]:

        if embeddings is not None and len(embeddings) != len(chunks):
            raise ValueError("Embedding count must match chunk count")

        db_chunks = []

        for index, chunk in enumerate(chunks):
            db_chunk = DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=chunk.page_content,
                chunk_metadata=chunk.metadata,
                embedding=embeddings[index] if embeddings is not None else None,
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

    async def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int = 3,
    ) -> list:

        # PostgreSQL: Use native pgvector search
        if self.db.get_bind().dialect.name == "postgresql":
            query = text("""
                SELECT
                    id,
                    document_id,
                    chunk_index,
                    content,
                    embedding <=> CAST(:query_embedding AS vector) AS cosine_distance
                FROM document_chunks
                WHERE embedding IS NOT NULL
                ORDER BY cosine_distance ASC
                LIMIT :top_k
            """)

            result = await self.db.execute(
                query,
                {
                    "query_embedding": str(query_embedding),
                    "top_k": top_k,
                },
            )

            return result.mappings().all()

        # SQLite: Calculate cosine distance in Python
        result = await self.db.execute(
            select(DocumentChunk).where(
                DocumentChunk.embedding.is_not(None)
            )
        )

        chunks = result.scalars().all()

        def cosine_distance(a, b):
            dot_product = sum(x * y for x, y in zip(a, b))
            norm_a = math.sqrt(sum(x * x for x in a))
            norm_b = math.sqrt(sum(y * y for y in b))

            if norm_a == 0 or norm_b == 0:
                return 1.0

            return 1 - (dot_product / (norm_a * norm_b))

        results = []

        for chunk in chunks:
            distance = cosine_distance(
                query_embedding,
                chunk.embedding,
            )

            results.append({
                "id": chunk.id,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "cosine_distance": distance,
            })

        results.sort(key=lambda item: item["cosine_distance"])

        return results[:top_k]