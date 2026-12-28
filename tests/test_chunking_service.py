from langchain_core.documents import Document

from app.services.chunking_service import split_documents


def test_split_documents():
    documents = [
        Document(
            page_content="A" * 2500,
            metadata={"source": "sample.pdf", "page": 1},
        )
    ]

    chunks = split_documents(documents)

    assert len(chunks) > 1
    assert chunks[0].metadata["source"] == "sample.pdf"
    assert chunks[0].metadata["page"] == 1
    assert all(len(chunk.page_content) <= 1000 for chunk in chunks)