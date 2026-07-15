from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Any, Protocol
import xml.etree.ElementTree as ET

from . import ocr_service

SUPPORTED_FORMATS = {"pdf", "docx", "txt", "image"}
IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "tiff", "tif", "webp"}


class DocumentHandler(Protocol):
    def __init__(self, file_path: Path, metadata: dict[str, Any] | None = None) -> None:
        ...

    def open(self) -> None:
        ...

    def extract(self) -> tuple[str, dict[str, Any]]:
        ...

    def close(self) -> None:
        ...


class TextHandler:
    def __init__(self, file_path: Path, metadata: dict[str, Any] | None = None) -> None:
        self.file_path = file_path
        self.metadata = metadata or {}
        self.handle: Any = None

    def open(self) -> None:
        self.handle = self.file_path.open("r", encoding="utf-8", errors="ignore")

    def extract(self) -> tuple[str, dict[str, Any]]:
        text = self.handle.read()
        metadata = {
            "file_format": "txt",
            "encoding": "utf-8",
            "character_count": len(text),
            "line_count": text.count("\n") + (1 if text else 0),
        }
        metadata.update(self.metadata)
        return text, metadata

    def close(self) -> None:
        if self.handle is not None:
            self.handle.close()
            self.handle = None


class DocxHandler:
    def __init__(self, file_path: Path, metadata: dict[str, Any] | None = None) -> None:
        self.file_path = file_path
        self.metadata = metadata or {}
        self.handle: zipfile.ZipFile | None = None

    def open(self) -> None:
        self.handle = zipfile.ZipFile(self.file_path)

    def extract(self) -> tuple[str, dict[str, Any]]:
        if self.handle is None:
            raise ValueError("The document archive was not opened")

        document_xml = self.handle.read("word/document.xml")
        root = ET.fromstring(document_xml)
        namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = [node.text or "" for node in root.findall(".//w:t", namespace)]
        text = "\n".join(paragraphs).strip()

        metadata = {
            "file_format": "docx",
            "character_count": len(text),
        }
        metadata.update(self.metadata)
        return text, metadata

    def close(self) -> None:
        if self.handle is not None:
            self.handle.close()
            self.handle = None


class PdfHandler:
    def __init__(self, file_path: Path, metadata: dict[str, Any] | None = None) -> None:
        self.file_path = file_path
        self.metadata = metadata or {}
        self.handle: Any = None

    def open(self) -> None:
        self.handle = None

    def extract(self) -> tuple[str, dict[str, Any]]:
        text = ""
        src_name = "none"
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(str(self.file_path))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            src_name = "pypdf"
        except Exception:
            try:
                import PyPDF2  # type: ignore

                reader = PyPDF2.PdfReader(str(self.file_path))
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
                src_name = "PyPDF2"
            except Exception:
                text = ""
                src_name = "unavailable"

        metadata = {
            "file_format": "pdf",
            "character_count": len(text),
            "pdf_src": src_name,
        }
        metadata.update(self.metadata)
        return text, metadata

    def close(self) -> None:
        self.handle = None


class ImageHandler:
    def __init__(self, file_path: Path, metadata: dict[str, Any] | None = None) -> None:
        self.file_path = file_path
        self.metadata = metadata or {}
        self.handle: Any = None

    def open(self) -> None:
        self.handle = None

    def extract(self) -> tuple[str, dict[str, Any]]:
        text = ocr_service.ocr_image(self.file_path)
        metadata = {
            "file_format": "image",
            "character_count": len(text),
            "ocr_used": True,
        }
        metadata.update(self.metadata)
        return text, metadata

    def close(self) -> None:
        self.handle = None


HANDLER_MAP: dict[str, type[DocumentHandler]] = {
    "txt": TextHandler,
    "docx": DocxHandler,
    "pdf": PdfHandler,
    "image": ImageHandler,
}


def ingest_document(
    file_path: str | Path,
    output_dir: str | Path | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    source_path = Path(file_path).expanduser().resolve()
    if not source_path.exists():
        raise FileNotFoundError(f"Could not locate the provided file: {source_path}")

    file_format = source_path.suffix.lower().lstrip(".")
    if file_format in IMAGE_EXTENSIONS:
        file_format = "image"

    if file_format not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported document format: {file_format}")

    handler_cls = HANDLER_MAP[file_format]
    handler = handler_cls(source_path, metadata=metadata)

    handler.open()
    try:
        text, extracted_metadata = handler.extract()
    finally:
        handler.close()

    raw_data_dir = Path(__file__).resolve().parent.parent / "data_store" / "raw_data"
    raw_data_dir.mkdir(parents=True, exist_ok=True)
    raw_file_path = raw_data_dir / source_path.name
    raw_file_path.write_bytes(source_path.read_bytes())

    target_dir = Path(output_dir or Path(__file__).parent.parent / "data_store" / "extracted_data")
    target_output_dir = target_dir.expanduser().resolve()
    target_output_dir.mkdir(parents=True, exist_ok=True)

    output_path = target_output_dir / f"{source_path.name}.extracted.txt"
    output_path.write_text(text, encoding="utf-8")

    result = {
        "text": text,
        "metadata": extracted_metadata,
        "source_path": str(source_path),
        "output_path": str(output_path) if output_path is not None else None,
    }
    result["metadata"].update({
        "source_path": str(source_path),
        "saved_to_disk": True,
        "raw_path": str(raw_file_path),
        "raw_data_saved": True,
    })
    return result
