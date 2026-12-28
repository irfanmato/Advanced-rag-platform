import asyncio

from sqlalchemy import func, select

from app.db.session import AsyncSessionLocal
from app.models.document import Document


async def check_documents():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(func.count()).select_from(Document)
        )

        print("Total documents:", result.scalar_one())

        documents = await db.execute(select(Document))
        for doc in documents.scalars().all():
            print({
                "id": str(doc.id),
                "filename": doc.filename,
                "total_pages": doc.total_pages,
                "file_size": doc.file_size,
            })


asyncio.run(check_documents())