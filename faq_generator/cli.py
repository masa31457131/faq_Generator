from __future__ import annotations

import argparse
import json
from typing import List

from .ai_client import AIClient
from .crm_loader import load_crm_records
from .faq_builder import build_faqs
from .pdf_loader import load_pdf_texts
from .utils import dump_json, now_iso


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CRMとPDFからFAQを生成するツール")
    parser.add_argument("--crm", required=True, help="CRM履歴ファイル (CSV/JSON/JSONL)")
    parser.add_argument("--pdf", action="append", default=[], help="PDFマニュアル (複数指定可)")
    parser.add_argument("--out", required=True, help="出力JSONパス")
    parser.add_argument("--max-questions", type=int, default=30, help="生成FAQ数")
    parser.add_argument("--force-heuristic", action="store_true", help="AIを使わずルールベース生成")
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    crm_records = load_crm_records(args.crm)
    manuals = load_pdf_texts(args.pdf) if args.pdf else []

    faqs = []
    ai_client = AIClient()
    if ai_client.enabled and not args.force_heuristic:
        try:
            faqs = ai_client.generate_faqs(crm_records, manuals, args.max_questions)
        except Exception:
            faqs = []

    if not faqs:
        faqs = build_faqs(crm_records, manuals, args.max_questions)

    payload = {
        "generated_at": now_iso(),
        "faqs": faqs,
    }

    dump_json(args.out, payload)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
