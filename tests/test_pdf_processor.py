from app.services.pdf_processor import (
    extract_pdf_metadata,
    extract_pdf_text,
    generate_file_hash,
    validate_pdf,
)


def test_extract_pdf_text():
    documents = extract_pdf_text("tests/Magic_Mato_Offer_Letter_irfan_AI.pdf")

    assert len(documents) > 0
    assert documents[0].page_content.strip() != ""

    print("Extracted pages:", len(documents))
    print("First page content:", documents[0].page_content[:200])


def test_validate_pdf():
    result = validate_pdf("tests/Magic_Mato_Offer_Letter_irfan_AI.pdf")

    assert result is True


def test_generate_file_hash():
    file_hash = generate_file_hash("tests/Magic_Mato_Offer_Letter_irfan_AI.pdf")

    assert len(file_hash) == 64
    assert isinstance(file_hash, str)

    print("PDF SHA-256:", file_hash)


def test_extract_pdf_metadata():
    metadata = extract_pdf_metadata("tests/Magic_Mato_Offer_Letter_irfan_AI.pdf")

    assert metadata["filename"] == "Magic_Mato_Offer_Letter_irfan_AI.pdf"
    assert metadata["total_pages"] > 0
    assert metadata["file_size"] > 0
    assert len(metadata["content_hash"]) == 64

    print("PDF Metadata:", metadata)
