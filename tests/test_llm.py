import os

import pytest

from app.services.llm_service import get_llm


@pytest.mark.skipif(
    os.getenv("RUN_LLM_INTEGRATION_TESTS") != "true",
    reason="Skipping real OpenRouter API test in CI",
)
def test_openrouter_llm_connection():
    llm = get_llm()
    response = llm.invoke("Say Hello Brother!")

    assert response.content.strip() != ""
