
from langchain_openrouter import ChatOpenRouter

from app.core.config import settings


def get_llm() -> ChatOpenRouter:
    return ChatOpenRouter(
        model=settings.LLM_MODEL,
        api_key=settings.OPENROUTER_API_KEY,
        base_url=settings.OPENROUTER_BASE_URL,
        temperature=0,
    )
