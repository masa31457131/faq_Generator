from __future__ import annotations

import os
from typing import Dict, List

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - optional dependency
    OpenAI = None


class AIClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.enabled = bool(self.api_key) and OpenAI is not None
        self._client = OpenAI(api_key=self.api_key) if self.enabled else None

    def generate_faqs(
        self,
        crm_records: List[Dict[str, object]],
        manuals: List[Dict[str, object]],
        max_questions: int,
    ) -> List[Dict[str, object]]:
        if not self.enabled:
            raise RuntimeError("OpenAI API is not configured.")

        crm_preview = [
            {
                "issue": rec.get("issue"),
                "question": rec.get("question"),
                "answer": rec.get("answer"),
                "category": rec.get("category"),
            }
            for rec in crm_records[:200]
        ]
        manual_preview = [
            {"path": doc.get("path"), "text": str(doc.get("text"))[:2000]}
            for doc in manuals
        ]

        prompt = (
            "あなたはカスタマーサポートのFAQ作成担当者です。"
            "CRMの顧客対応履歴とPDFマニュアルの抜粋から、"
            "FAQを日本語で作成してください。"
            "質問と回答は簡潔かつ明確にし、カテゴリを付与してください。"
            "次のJSON形式で出力してください。"
            "{""faqs"": [{""question"": ""..."", ""answer"": ""..."", ""category"": ""...""}]}"
        )

        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "FAQ生成アシスタント"},
                {
                    "role": "user",
                    "content": f"{prompt}\nCRM: {crm_preview}\nManuals: {manual_preview}",
                },
            ],
            temperature=0.3,
        )

        content = response.choices[0].message.content or "{}"
        return _parse_faqs(content, max_questions)


def _parse_faqs(content: str, max_questions: int) -> List[Dict[str, object]]:
    import json

    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        return []

    faqs = payload.get("faqs", []) if isinstance(payload, dict) else []
    results: List[Dict[str, object]] = []
    for item in faqs:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question") or "").strip()
        answer = str(item.get("answer") or "").strip()
        if not question or not answer:
            continue
        results.append(
            {
                "question": question,
                "answer": answer,
                "category": str(item.get("category") or "一般").strip(),
                "sources": ["crm", "manual"],
            }
        )
        if len(results) >= max_questions:
            break
    return results
