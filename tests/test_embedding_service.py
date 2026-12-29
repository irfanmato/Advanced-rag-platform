from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding,
)


def test_generate_embeddings():
    texts = [
        "Artificial Intelligence is changing the world.",
        "कृत्रिम बुद्धिमत्ता दुनिया को बदल रही है।",
    ]

    embeddings = generate_embeddings(texts)

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384
    assert len(embeddings[1]) == 384


def test_generate_query_embedding():
    query = "What is Artificial Intelligence?"
    embedding = generate_query_embedding(query)
    assert len(embedding) == 384