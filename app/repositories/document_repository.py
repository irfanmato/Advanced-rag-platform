from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document

class DocumentRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        filename: str,
        content_hash: str,
    ) -> Document:

        document = Document(
            filename=filename,
            content_hash=content_hash,
            status="pending",
        )

        self.db.add(document)

        await self.db.commit()
        await self.db.refresh(document)

        return document

    async def get_by_id(
        self,
        document_id: UUID,
    ) -> Document | None:

        result = await self.db.execute(
            select(Document).where(Document.id == document_id)
        )

        return result.scalar_one_or_none()

    async def get_all(self) -> list[Document]:

        result = await self.db.execute(
            select(Document).order_by(Document.created_at.desc())
        )

        return list(result.scalars().all())
