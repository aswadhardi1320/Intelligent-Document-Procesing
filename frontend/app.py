from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.document_ingestion import ingest_document

st.set_page_config(page_title="Document Ingestion", page_icon="📄", layout="centered")
st.title("Document Ingestion")
st.caption("Upload one or more documents or images and extract their text together.")

UPLOAD_ROOT = ROOT_DIR / "data_store" / "uploads"
EXTRACTED_ROOT = ROOT_DIR / "data_store" / "extracted_data"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
EXTRACTED_ROOT.mkdir(parents=True, exist_ok=True)

st.subheader("Upload files")
uploaded_files = st.file_uploader(
    "Upload text files, PDFs, DOCX files, or images",
    type=["txt", "pdf", "docx", "png", "jpg", "jpeg"],
    key="combined_upload",
    accept_multiple_files=True,
)
ingest_button = st.button("Ingest selected files", use_container_width=True)


def save_uploaded_file(uploaded_file) -> Path:
    destination = UPLOAD_ROOT / uploaded_file.name
    destination.write_bytes(uploaded_file.getvalue())
    return destination


if ingest_button and uploaded_files:
    with st.spinner("Ingesting selected files..."):
        results = []
        for uploaded_file in uploaded_files:
            source_path = save_uploaded_file(uploaded_file)
            results.append(ingest_document(source_path, output_dir=EXTRACTED_ROOT))

    st.success(f"Processed {len(results)} file(s)")
    for index, result in enumerate(results, start=1):
        st.subheader(f"File {index}")
        st.write("**Source file:**", Path(result["source_path"]).name)
        st.write("**Saved output:**", result["output_path"])
        st.text_area(
            "Extracted text",
            value=result["text"] or "No text extracted.",
            height=180,
            key=f"combined_result_text_{index}",
        )
        st.json(result["metadata"])
