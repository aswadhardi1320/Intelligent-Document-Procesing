from __future__ import annotations

from src.text_cleaning_and_preprocessing import (
    clean_text,
    normalize_text,
    preprocess_document,
    preprocess_ingestion_result,
    tokenize_text,
)


def test_clean_text_removes_noise_and_normalizes_whitespace() -> None:
    text = "  Hello,   WORLD!!!  This is a test.  "

    cleaned = clean_text(text)

    assert cleaned == "hello world this is a test"


def test_tokenize_text_uses_gensim_simple_preprocess() -> None:
    text = "Hello world from gensim preprocessing"

    tokens = tokenize_text(text)

    assert tokens == [["hello", "world", "from", "gensim", "preprocessing"]]


def test_preprocess_document_returns_cleaned_normalized_and_tokenized_output() -> None:
    text = "Hello, WORLD!!! This is a test."

    result = preprocess_document(text)

    assert result["cleaned_text"] == "hello world this is a test"
    assert result["normalized_text"] == "hello world this is a test"
    assert result["tokens"] == [["hello", "world", "this", "is", "a", "test"]]


def test_preprocess_ingestion_result_uses_ingested_text() -> None:
    ingestion_result = {
        "text": "This is a sample document for NLP.",
        "metadata": {"file_format": "txt"},
    }

    result = preprocess_ingestion_result(ingestion_result)

    assert result["cleaned_text"] == "this is a sample document for nlp"
    assert result["tokens"][0][0] == "this"
