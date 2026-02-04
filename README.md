# FAQ Generator

CRMに蓄積したカスタマーサービス関連の顧客対応履歴と、PDFマニュアルからFAQを自動生成するPythonツールです。CRMデータとPDFを取り込み、AI（OpenAI API）またはルールベースのフォールバックでFAQ案を生成します。

## できること
- CRM対応履歴（CSV/JSON）から質問・回答候補を抽出
- PDFマニュアルからFAQ候補の文脈を抽出
- AIによるFAQ生成（OpenAI APIが設定されている場合）
- OpenAI未設定時はルールベースでFAQを自動生成

## セットアップ
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> **注**: OpenAI APIを使う場合は `OPENAI_API_KEY` を設定してください。

## 使い方
```bash
python -m faq_generator.cli \
  --crm data/crm.csv \
  --pdf data/manual.pdf \
  --out output/faq.json
```

### 主要オプション
- `--crm`: CRM履歴（CSV/JSON/JSONL）
- `--pdf`: PDFマニュアル（複数指定可）
- `--out`: 出力ファイル（JSON）
- `--max-questions`: 生成するFAQ数（デフォルト: 30）

## 入力フォーマット
### CRM CSV（例）
```csv
issue,question,answer,category,tags
ログインできない,パスワードを忘れた,パスワード再設定リンクをご案内,アカウント,login;password
```

### CRM JSON（例）
```json
[
  {
    "issue": "ログインできない",
    "question": "パスワードを忘れた",
    "answer": "パスワード再設定リンクをご案内",
    "category": "アカウント",
    "tags": ["login", "password"]
  }
]
```

## 出力フォーマット
```json
{
  "generated_at": "2024-01-01T00:00:00Z",
  "faqs": [
    {
      "question": "パスワードを忘れた場合はどうすれば良いですか？",
      "answer": "ログイン画面の『パスワード再設定』から手続きを行ってください。",
      "category": "アカウント",
      "sources": ["crm", "manual.pdf"]
    }
  ]
}
```

## メモ
- OpenAI APIのモデルは `OPENAI_MODEL`（例: `gpt-4o-mini`）で指定できます。
- OpenAI APIが使えない場合は、ルールベースのFAQ生成でフォールバックします。

## ライセンス
MIT
