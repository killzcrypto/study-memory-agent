import json
import re
import uuid
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path


DATA_DIR = Path("data")
DOCUMENT_INDEX_PATH = DATA_DIR / "documents.json"
SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}


def _load_index() -> dict:
    if not DOCUMENT_INDEX_PATH.exists():
        return {"documents": [], "chunks": []}
    with DOCUMENT_INDEX_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _save_index(index: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DOCUMENT_INDEX_PATH.open("w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


def extract_text_from_upload(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file type: {suffix}. Supported: {allowed}")

    if suffix in {".txt", ".md"}:
        return content.decode("utf-8", errors="ignore")

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF upload requires the pypdf package. Please install dependencies first.") from exc

        reader = PdfReader(BytesIO(content))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n\n".join(pages)

    return ""


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not cleaned:
        return []

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
    chunks: list[str] = []
    current = ""

    def split_long_piece(piece: str) -> None:
        start = 0
        while start < len(piece):
            end = min(start + chunk_size, len(piece))
            chunk = piece[start:end].strip()
            if chunk:
                chunks.append(chunk)
            if end >= len(piece):
                break
            start = max(end - overlap, start + 1)

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            if current.strip():
                chunks.append(current.strip())
                current = ""
            split_long_piece(paragraph)
            continue

        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current.strip():
                chunks.append(current.strip())
            current = paragraph

    if current.strip():
        chunks.append(current.strip())

    return chunks


def register_document(filename: str, chunks: list[str]) -> dict:
    index = _load_index()
    document_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    document = {
        "id": document_id,
        "filename": filename,
        "chunk_count": len(chunks),
        "created_at": created_at,
    }

    chunk_records = []
    for i, text in enumerate(chunks):
        chunk_records.append(
            {
                "document_id": document_id,
                "filename": filename,
                "chunk_index": i,
                "text": text,
                "created_at": created_at,
            }
        )

    index["documents"].append(document)
    index["chunks"].extend(chunk_records)
    _save_index(index)
    return document


def register_manual_text(text: str) -> None:
    index = _load_index()
    created_at = datetime.now(timezone.utc).isoformat()
    index["chunks"].append(
        {
            "document_id": "manual",
            "filename": "手动录入",
            "chunk_index": None,
            "text": text,
            "created_at": created_at,
        }
    )
    _save_index(index)


def list_documents() -> list[dict]:
    return _load_index().get("documents", [])


def find_chunk_source(text: str) -> dict:
    for chunk in _load_index().get("chunks", []):
        if chunk.get("text") == text:
            return {
                "source": chunk.get("filename") or "未知来源",
                "chunk_index": chunk.get("chunk_index"),
                "text": text,
            }
    return {"source": "历史文本 / 未记录来源", "chunk_index": None, "text": text}
