# Document Sentiment Analysis Platform

## Overview

A document-based sentiment analysis system that processes collections of text documents and automatically determines sentiment polarity (positive, negative, neutral) with confidence scores.
The platform is designed to handle large-scale document ingestion and analysis, providing insights into sentiment trends and distributions across various document types.

The platform supports batch document ingestion, NLP preprocessing, machine learning inference, and sentiment analytics.

---

## Objectives

- Analyze sentiment across large collections of documents.
- Extract sentiment classification and confidence scores.
- Provide aggregated insights across document collections.
- Enable future expansion into topic modeling and analysis, emotion detection, and document intelligence.

---

## Features

### Document Processing
- Upload and process multiple document formats:
  - TXT
  - PDF
  - DOCX
  - Image (OCR-enabled)

- Raw upload storage: `data_store/raw_data`
- Extracted text storage: `data_store/extracted_data`

### NLP Pipeline
- Text extraction
- Cleaning and normalization
- Tokenization
- Sentiment prediction

### Sentiment Analysis
- Classification:
  - Positive
  - Neutral
  - Negative

- Prediction metadata:
  - Sentiment label and trends
  - Confidence score
  - Processing timestamp
  - Document reference

### Analytics
- Sentiment distribution
- Document sentiment ranking
- Sentiment trends
- Keyword sentiment analysis

---

## Getting Started

1. Install project dependencies in your Python environment:

   ```bash
   cd /Users/aswadhardi/Computing/projects/NLP-Projects/Sentiment-Analysis
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

   If you don’t have `requirements.txt`, install at least:

   ```bash
   uv pip install streamlit gensim nltk pypdf
   ```

2. Run the Streamlit frontend to test ingestion and OCR:

   ```bash
   streamlit run frontend/app.py
   ```

3. Upload a document or image in the browser.

   - Raw uploads are saved to `data_store/raw_data`
   - Extracted text is saved to `data_store/extracted_data`


## Docker & Database

This project can connect to a Docker-hosted database for persistence.

- Use the provided Docker compose configuration in `config/setting.yaml`.
- The current compose file starts Postgres, Redis, MongoDB, and Jupyter.
- The application should connect to the Postgres service on `localhost:5432`.

Example environment variables:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=postgres
export DB_USER=postgres
export DB_PASSWORD=postgres
```

Your Docker compose config currently defines Postgres like this:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
```

If you want to use a separate YAML config for application settings, keep it in `config/setting.yaml` or add a dedicated `config/database.yaml` file and point your backend code there.

Once your Docker database is running, configure the connection details through environment variables or your chosen config file, then update the backend persistence module to read those values.


## Current Project Structure

- `src/document_ingestion.py` — handles file loading, extraction, and OCR integration
- `src/text_cleaning_and_preprocessing.py` — cleans, normalizes, and tokenizes extracted text
- `src/ocr_service.py` — image-to-text OCR helper
- `frontend/app.py` — Streamlit UI for uploading documents and extracting text
- `database/config.py` — load database settings from environment variables
- `database/connection.py` — SQLAlchemy Postgres connection helper
- `data_store/` — persisted raw uploads and extracted outputs
- `tests/` — regression coverage for ingestion and preprocessing

---

Sentiment-Analysis/
│
├── notebooks/
│   ├── exploration.ipynb
│   ├── sentiment_analysis.ipynb
│   ├── model_training.ipynb
│   └── evaluation.ipynb
│
├── src/
│   ├── document_ingestion.py
│   ├── text_cleaning_and_preprocessing.py
│   ├── ocr_service.py
│
├── frontend/
│   └── app.py
│
├── data_store/
│   ├── raw_data/
│   └── extracted_data/
│
├── config/
│   └── settings.yaml
│
├── database/
│
├── tests/
│   ├── test_document_ingestion.py
│   └── test_text_cleaning_and_preprocessing.py
│
└── README.md




---

# High-Level System Architecture
![alt text](diagrams/HighLevelArchitecture.png)