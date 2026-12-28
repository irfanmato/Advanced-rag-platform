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
        total_pages: int,
        file_size: int,
        commit: bool = True,
    ) -> Document:

        document = Document(
            filename=filename,
            content_hash=content_hash,
            total_pages=total_pages,
            file_size=file_size,
            status="pending",
        )

        self.db.add(document)

        if commit:
            await self.db.commit()
            await self.db.refresh(document)
        else:
            await self.db.flush()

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

    async def get_by_hash(self, content_hash: str) -> Document | None:
        result = await self.db.execute(
            select(Document).where(
                Document.content_hash == content_hash
            )
        )
        return result.scalar_one_or_none()
