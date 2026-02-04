from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, Iterable, List

from .utils import normalize_tags


def _normalize_record(record: Dict[str, object]) -> Dict[str, object]:
    return {
        "issue": str(record.get("issue") or "").strip(),
        "question": str(record.get("question") or "").strip(),
        "answer": str(record.get("answer") or "").strip(),
        "category": str(record.get("category") or "一般").strip(),
        "tags": normalize_tags(record.get("tags")),
        "source": "crm",
    }


def load_crm_records(path: str) -> List[Dict[str, object]]:
    filepath = Path(path)
    if not filepath.exists():
        raise FileNotFoundError(f"CRM file not found: {path}")

    if filepath.suffix.lower() in {".json", ".jsonl"}:
        return _load_json(filepath)

    if filepath.suffix.lower() in {".csv", ".tsv"}:
        return _load_csv(filepath)

    raise ValueError(f"Unsupported CRM file type: {filepath.suffix}")


def _load_json(filepath: Path) -> List[Dict[str, object]]:
    records: List[Dict[str, object]] = []
    if filepath.suffix.lower() == ".jsonl":
        with filepath.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                records.append(_normalize_record(json.loads(line)))
        return records

    with filepath.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if isinstance(payload, list):
        for entry in payload:
            if isinstance(entry, dict):
                records.append(_normalize_record(entry))
        return records

    if isinstance(payload, dict):
        items = payload.get("records")
        if isinstance(items, list):
            for entry in items:
                if isinstance(entry, dict):
                    records.append(_normalize_record(entry))
        return records

    return records


def _load_csv(filepath: Path) -> List[Dict[str, object]]:
    records: List[Dict[str, object]] = []
    with filepath.open("r", encoding="utf-8") as handle:
        delimiter = "," if filepath.suffix.lower() == ".csv" else "\t"
        reader = csv.DictReader(handle, delimiter=delimiter)
        for row in reader:
            records.append(_normalize_record(row))
    return records
