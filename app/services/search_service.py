from app.repositories.chunk_repository import ChunkRepository
from app.services.embedding_service import generate_query_embedding


async def search_similar_chunks(
    db,
    query: str,
    top_k: int = 3,
):
    query_embedding = generate_query_embedding(query)

    repository = ChunkRepository(db)

    results = await repository.similarity_search(
        query_embedding=query_embedding,
        top_k=top_k,
    )

    return results