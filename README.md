# Webアプリケーション自動生成Agent

Claude Agent SDKを使用して、Webアプリケーションを自動生成するツールです。

## 概要

このツールは、ユーザーの自然言語指示から、フロントエンド（Vite + React + TypeScript）とバックエンド（FastAPI）を自動生成します。

### Agent構成

```
[統括Agent]
   ├─> 企画Subagent (要件定義・API仕様設計)
   ├─> フロントエンドSubagent (React UI実装)
   └─> バックエンドSubagent (FastAPI実装)
```

## 必要な環境

- Python 3.9以上
- Node.js 18以上
- Claude API キー

## セットアップ

### 1. Claude Agent SDKのインストール

```bash
cd /Users/kentaronagasawa/Documents/claude_space/webapp_agent/agent

# uvを使用する場合（推奨）
uv init
uv add claude-agent-sdk

# または pipを使用
python3 -m venv .venv
source .venv/bin/activate
pip install claude-agent-sdk
```

### 2. API キーの設定

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

## 使用方法

### 基本的な使い方

```bash
cd /Users/kentaronagasawa/Documents/claude_space/webapp_agent/agent

# uvを使用する場合
uv run main.py "ToDoアプリを作って"

# または
python main.py "タスク管理アプリケーションを作成してください"
```

### 実行例

```bash
# シンプルなToDoアプリ
python main.py "ToDoリストアプリを作って。タスクの追加、完了、削除ができるようにしてください"

# ブログシステム
python main.py "ブログ投稿システムを作成。記事の作成、編集、削除、一覧表示機能を実装してください"

# 在庫管理システム
python main.py "商品在庫管理アプリ。商品の登録、在庫数の管理、検索機能を含めてください"
```

## プロジェクト構造

```
webapp_agent/
├── agent/
│   └── main.py              # 統括agent + subagent定義
├── shared/
│   ├── requirements.md      # 要件仕様書（生成される）
│   ├── api-spec.yaml        # OpenAPI仕様（生成される）
│   ├── schema.sql           # DBスキーマ（生成される）
│   └── project-structure.md # 構成案（生成される）
├── frontend/                # フロントエンド（生成される）
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── backend/                 # バックエンド（生成される）
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   └── routes/
│   └── requirements.txt
└── README.md
```

## 生成後の起動方法

### フロントエンド

```bash
cd frontend
npm install
npm run dev
```

ブラウザで http://localhost:5173 を開く

### バックエンド

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

APIドキュメント: http://localhost:8000/docs

### テスト実行

#### フロントエンド（Playwright）

```bash
cd frontend
npm install @playwright/test
npx playwright install
npx playwright test
```

#### バックエンド（pytest）

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest
```

## 技術スタック

### フロントエンド
- **Vite**: ビルドツール
- **React**: UIフレームワーク
- **TypeScript**: 型安全性
- **Tailwind CSS**: スタイリング
- **React Router**: ルーティング
- **Playwright**: E2Eテスト

### バックエンド
- **FastAPI**: Webフレームワーク
- **SQLAlchemy**: ORM
- **Pydantic**: データバリデーション
- **SQLite**: データベース
- **pytest**: テスト

## デプロイ

### GitHub Pages（フロントエンド）

```bash
cd frontend
npm run build
# gh-pagesブランチにデプロイ
```

### Google Cloud Run（バックエンド）

```bash
cd backend
# Dockerfileを作成
docker build -t webapp-backend .
# Cloud Runにデプロイ
gcloud run deploy webapp-backend --source .
```

## トラブルシューティング

### API キーエラー

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### インポートエラー

```bash
pip install --upgrade claude-agent-sdk
```

### ポート競合

フロントエンド: vite.config.ts でポート変更
バックエンド: `uvicorn app.main:app --port 8001`

## 参考リンク

- [Claude Agent SDK ドキュメント](https://platform.claude.com/docs/en/agent-sdk)
- [Subagents ガイド](https://platform.claude.com/docs/en/agent-sdk/subagents.md)
- [FastAPI ドキュメント](https://fastapi.tiangolo.com/)
- [Vite ドキュメント](https://vitejs.dev/)

## ライセンス

MIT License
