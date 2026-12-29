
from functools import lru_cache

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    return GoogleGenerativeAIEmbeddings(
        model=settings.GOOGLE_EMBEDDING_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        output_dimensionality=settings.GOOGLE_EMBEDDING_DIMENSIONS,
    )


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    return model.embed_documents(texts)


def generate_query_embedding(text: str) -> list[float]:
    model = get_embedding_model()
    return model.embed_query(text)

