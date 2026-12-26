from langchain_community.document_loaders import PyPDFLoader
import hashlib
from pathlib import Path
from pypdf import PdfReader

def extract_pdf_text(file_path: str):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    return documents


def validate_pdf(file_path: str) -> bool:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("PDF file does not exist")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are allowed")

    if path.stat().st_size == 0:
        raise ValueError("PDF file is empty")

    try:
        reader = PdfReader(str(path))

        if len(reader.pages) == 0:
            raise ValueError("PDF contains no pages")

    except Exception as exc:
        raise ValueError("Invalid or corrupted PDF") from exc

    return True

def generate_file_hash(file_path: str) -> str:
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


from pathlib import Path


def extract_pdf_metadata(file_path: str) -> dict:
    path = Path(file_path)
    reader = PdfReader(str(path))

    return {
        "filename": path.name,
        "total_pages": len(reader.pages),
        "file_size": path.stat().st_size,
        "content_hash": generate_file_hash(file_path),
    }
