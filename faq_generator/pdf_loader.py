from __future__ import annotations

from pathlib import Path
from typing import Dict, List

try:
    import pdfplumber
except ImportError:  # pragma: no cover - optional dependency
    pdfplumber = None


def load_pdf_texts(paths: List[str]) -> List[Dict[str, object]]:
    if not paths:
        return []
    if pdfplumber is None:
        raise RuntimeError("pdfplumber is required to read PDF files. Install it via pip.")

    results: List[Dict[str, object]] = []
    for path in paths:
        filepath = Path(path)
        if not filepath.exists():
            raise FileNotFoundError(f"PDF not found: {path}")
        with pdfplumber.open(filepath) as pdf:
            pages_text = []
            for page in pdf.pages:
                text = page.extract_text() or ""
                if text.strip():
                    pages_text.append(text.strip())
            results.append({
                "path": filepath.name,
                "text": "\n".join(pages_text),
                "source": "manual",
            })
    return results
