
from app.services.llm_service import get_llm


def test_openrouter_llm_connection():
    llm = get_llm()

    response = llm.invoke(
        "Reply with greeting: Hello Brother ! Chusega kya ?"
    )

    assert response.content
    print("LLM Response:", response.content)
