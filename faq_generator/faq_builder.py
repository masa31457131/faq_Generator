from __future__ import annotations

import itertools
import re
from collections import Counter
from typing import Dict, List

from .utils import normalize_tags


QUESTION_SUFFIXES = ("？", "?", "ですか", "方法", "やり方")


def build_faqs(
    crm_records: List[Dict[str, object]],
    manuals: List[Dict[str, object]],
    max_questions: int,
) -> List[Dict[str, object]]:
    candidate_questions = _from_crm(crm_records)
    candidate_questions.extend(_from_manuals(manuals))

    deduped: Dict[str, Dict[str, object]] = {}
    for item in candidate_questions:
        key = item["question"]
        if key not in deduped:
            deduped[key] = item

    ranked = _rank_by_keyword_score(list(deduped.values()))
    return ranked[:max_questions]


def _from_crm(records: List[Dict[str, object]]) -> List[Dict[str, object]]:
    faqs: List[Dict[str, object]] = []
    for record in records:
        question = str(record.get("question") or record.get("issue") or "").strip()
        answer = str(record.get("answer") or "").strip()
        if not question or not answer:
            continue
        if not _is_question_like(question):
            question = f"{question}の解決方法は？"
        faqs.append(
            {
                "question": question,
                "answer": answer,
                "category": str(record.get("category") or "一般").strip(),
                "sources": ["crm"],
                "tags": normalize_tags(record.get("tags")),
            }
        )
    return faqs


def _from_manuals(manuals: List[Dict[str, object]]) -> List[Dict[str, object]]:
    faqs: List[Dict[str, object]] = []
    for manual in manuals:
        text = str(manual.get("text") or "")
        if not text:
            continue
        sentences = _split_sentences(text)
        for sentence in sentences:
            if _is_question_like(sentence):
                answer = _find_best_answer(sentence, sentences)
                if not answer:
                    continue
                faqs.append(
                    {
                        "question": sentence.strip(),
                        "answer": answer.strip(),
                        "category": "マニュアル",
                        "sources": [manual.get("path") or "manual"],
                        "tags": [],
                    }
                )
    return faqs


def _split_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[。！？\?])", cleaned)
    return [part.strip() for part in parts if part.strip()]


def _is_question_like(text: str) -> bool:
    return any(text.strip().endswith(suffix) for suffix in QUESTION_SUFFIXES)


def _find_best_answer(question: str, sentences: List[str]) -> str:
    index = sentences.index(question)
    candidates = sentences[index + 1 : index + 4]
    if not candidates:
        return ""
    return max(candidates, key=len)


def _rank_by_keyword_score(items: List[Dict[str, object]]) -> List[Dict[str, object]]:
    tokens = list(itertools.chain.from_iterable(_tokenize(item["question"]) for item in items))
    counts = Counter(tokens)

    def score(item: Dict[str, object]) -> int:
        return sum(counts[token] for token in _tokenize(item["question"]))

    return sorted(items, key=score, reverse=True)


def _tokenize(text: str) -> List[str]:
    return [token for token in re.split(r"[^\wぁ-んァ-ン一-龥]+", text) if token]
