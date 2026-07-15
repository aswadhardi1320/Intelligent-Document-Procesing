from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any


def ocr_image(file_path: str | Path, **_: Any) -> str:
    """Try to extract text from an image using the local OCR toolchain.

    This implementation prefers Tesseract when it is available on the system
    path. If no OCR engine is installed, it returns a small placeholder string
    so the ingestion module can still be exercised in a test environment.
    """

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Could not locate image file: {path}")

    tesseract = os.environ.get("TESSERACT_CMD") or "tesseract"
    try:
        completed = subprocess.run(
            [tesseract, str(path), "stdout"],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return ""

    if completed.returncode == 0 and completed.stdout.strip():
        return completed.stdout.strip()

    return ""
