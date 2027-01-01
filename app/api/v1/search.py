from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.search_service import search_similar_chunks

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/")
async def search_documents(
    query: str = Query(..., min_length=2),
    top_k: int = Query(default=3, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    try:
        results = await search_similar_chunks(
            db=db,
            query=query,
            top_k=top_k,
        )

        return {
            "query": query,
            "total_results": len(results),
            "results": [
                {
                    "id": str(result["id"]),
                    "document_id": str(result["document_id"]),
                    "chunk_index": result["chunk_index"],
                    "content": result["content"],
                    "cosine_distance": float(result["cosine_distance"]),
                }
                for result in results
            ],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to perform vector search",
        ) from exc