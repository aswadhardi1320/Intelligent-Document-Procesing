
from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from gensim.utils import simple_preprocess


def clean_text(text: str) -> str:
    """Clean a raw document string into a normalized plain-text form."""
    if not text:
        return ""

    cleaned = text.replace("\n", " ")
    cleaned = re.sub(r"http\S+|www\.\S+", " ", cleaned)
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip().lower()
    return cleaned


def normalize_text(text: str) -> str:
    """Normalize text by lowercasing and collapsing whitespace."""
    return clean_text(text)


def tokenize_text(text: str) -> list[list[str]]:
    """Tokenize text using gensim when available and fall back to regex otherwise."""
    if not text:
        return []

    if simple_preprocess is not None:
        return [simple_preprocess(text, deacc=True)]

    cleaned = clean_text(text)
    tokens = re.findall(r"[a-z0-9]+", cleaned)
    return [tokens]


def preprocess_document(text: str) -> dict[str, Any]:
    """Run the full text-cleaning pipeline for a single document string."""
    cleaned_text = clean_text(text)
    normalized_text = normalize_text(cleaned_text)
    tokens = tokenize_text(normalized_text)

    return {
        "cleaned_text": cleaned_text,
        "normalized_text": normalized_text,
        "tokens": tokens,
    }


def preprocess_ingestion_result(ingestion_result: dict[str, Any]) -> dict[str, Any]:
    """Interface helper that uses the output from the ingestion module."""
    text = ingestion_result.get("text", "")
    processed = preprocess_document(text)
    processed["source_metadata"] = ingestion_result.get("metadata", {})
    processed["source_path"] = ingestion_result.get("source_path")
    processed["output_path"] = ingestion_result.get("output_path")
    return processed


def preprocess_ingested_document(
    file_path: str | Path,
    output_dir: str | Path | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run ingestion and then apply the preprocessing pipeline."""
    from .document_ingestion import ingest_document

    ingestion_result = ingest_document(file_path, output_dir=output_dir, metadata=metadata)
    return preprocess_ingestion_result(ingestion_result)

