from __future__ import annotations

import datetime as dt
import json
from typing import Iterable, List


def now_iso() -> str:
    return dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def normalize_tags(tags: object) -> List[str]:
    if tags is None:
        return []
    if isinstance(tags, str):
        return [tag.strip() for tag in tags.split(";") if tag.strip()]
    if isinstance(tags, Iterable):
        return [str(tag).strip() for tag in tags if str(tag).strip()]
    return [str(tags)]


def dump_json(path: str, payload: object) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
