from __future__ import annotations

import zipfile
from pathlib import Path
from unittest.mock import patch

import pytest

from src.document_ingestion import ingest_document


def test_ingests_txt_documents_and_writes_output(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    source.write_text("Hello from the ingestion module", encoding="utf-8")

    result = ingest_document(source, output_dir=tmp_path)

    assert result["text"] == "Hello from the ingestion module"
    assert result["metadata"]["file_format"] == "txt"
    assert (tmp_path / "notes.txt.extracted.txt").exists()


def test_ingests_docx_documents_with_zip_xml(tmp_path: Path) -> None:
    source = tmp_path / "letter.docx"
    docx_xml = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\">
      <w:body>
        <w:p><w:r><w:t>Docx text</w:t></w:r></w:p>
      </w:body>
    </w:document>"""

    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
            <Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">
              <Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>
              <Default Extension=\"xml\" ContentType=\"application/xml\"/>
              <Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>
            </Types>""",
        )
        archive.writestr(
            "_rels/.rels",
            """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
            <Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">
              <Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>
            </Relationships>""",
        )
        archive.writestr("word/document.xml", docx_xml)
        archive.writestr(
            "word/_rels/document.xml.rels",
            """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
            <Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"/>""",
        )

    result = ingest_document(source, output_dir=tmp_path)

    assert result["text"] == "Docx text"
    assert result["metadata"]["file_format"] == "docx"


def test_image_documents_use_ocr_handler(tmp_path: Path) -> None:
    source = tmp_path / "scan.png"
    source.write_bytes(b"not-a-real-image")

    with patch("src.document_ingestion.ocr_service.ocr_image", return_value="ocr output") as mocked_ocr:
        result = ingest_document(source, output_dir=tmp_path)

    mocked_ocr.assert_called_once_with(source)
    assert result["text"] == "ocr output"
    assert result["metadata"]["file_format"] == "image"
