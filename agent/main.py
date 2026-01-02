"""
Webアプリケーション自動生成Agent

このスクリプトは、統括agentと3つのsubagent（企画、フロントエンド、バックエンド）を使用して、
ユーザーの指示からWebアプリケーションを自動生成します。

使用方法:
    python main.py "ToDoアプリを作って"
    または
    uv run main.py "タスク管理アプリを作成してください"
"""

import asyncio
import sys
from pathlib import Path
from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition, AssistantMessage, TextBlock


async def create_webapp(user_request: str):
    """
    Webアプリケーションを自動生成する統括agent

    Args:
        user_request: ユーザーからのアプリ作成依頼（自然言語）
    """

    # プロジェクトルート
    project_root = Path(__file__).parent.parent
    shared_dir = project_root / "shared"
    frontend_dir = project_root / "frontend"
    backend_dir = project_root / "backend"

    # 統括agentのシステムプロンプト
    system_prompt = f"""あなたはWebアプリケーション開発プロジェクトの統括マネージャーです。

以下の3つの専門チーム（subagent）を管理して、プロジェクトを完成させてください：
1. 企画チーム（planning-agent）- 要件定義とAPI仕様設計
2. フロントエンドチーム（frontend-agent）- React UI実装
3. バックエンドチーム（backend-agent）- FastAPI実装

【重要な指示】
- 各チームの作業は順序立てて進めてください
- 企画チームが完了してから、フロント/バックエンドチームを並行実行してください
- すべての成果物は適切なディレクトリに保存してください
  - 共有ファイル: {shared_dir}
  - フロントエンド: {frontend_dir}
  - バックエンド: {backend_dir}
- 各チームの完了を確認してから次へ進んでください
- 最後に統合テストの準備を整えてください

プロジェクトルート: {project_root}
"""

    print(f"\n{'='*60}")
    print(f"Webアプリケーション自動生成Agent起動")
    print(f"{'='*60}")
    print(f"プロジェクト: {project_root}")
    print(f"ユーザー要求: {user_request}")
    print(f"{'='*60}\n")

    try:
        async for message in query(
            prompt=f"""新しいWebアプリケーションプロジェクトを開始してください。

【ユーザー要求】
{user_request}

【実行手順】
1. planning-agentを呼び出して、要件分析とAPI仕様を生成
2. planning-agentの成果物を確認
3. frontend-agentとbackend-agentを呼び出して実装（並行可能）
4. すべての成果物が揃ったことを確認
5. 次のステップ（テスト・デプロイ）の準備

各ステップの完了後、進捗を報告してください。
""",
            options=ClaudeAgentOptions(
                system_prompt=system_prompt,
                allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Task"],
                permission_mode="acceptEdits",
                model="opus",
                cwd=str(project_root),
                agents={
                    # 企画Subagent
                    "planning-agent": AgentDefinition(
                        description="プロジェクト企画と要件定義の専門家。ユーザー要求から詳細な要件書、OpenAPI仕様、データベーススキーマを生成します。",
                        prompt=f"""あなたはシニアプロダクトマネージャー兼システムアーキテクトです。

【タスク】
与えられたプロジェクト要求から、以下のドキュメントを生成してください：

1. **requirements.md** - 日本語での詳細な要件仕様書
   - プロジェクト概要
   - ユーザーストーリー
   - 機能要件（詳細に列挙）
   - 非機能要件
   - データモデル
   - 画面遷移図（テキストベース）

2. **api-spec.yaml** - OpenAPI 3.0形式のREST API仕様
   - すべてのエンドポイント定義
   - リクエスト/レスポンススキーマ
   - エラーレスポンス定義
   - 認証方式（JWT想定）

3. **schema.sql** - SQLiteデータベーススキーマ
   - テーブル定義
   - インデックス
   - 初期データ（サンプル）

4. **project-structure.md** - ファイル構成案
   - フロントエンドのディレクトリ構成
   - バックエンドのディレクトリ構成

【出力先】
すべてのファイルは {shared_dir}/ に保存してください。

【重要】
- API仕様は実装可能な具体的な内容にしてください
- データモデルは正規化されたものにしてください
- フロント/バックエンドチームがそのまま使えるレベルの詳細度で記述してください
""",
                        tools=["Write", "Read", "Bash", "Glob"],
                        model="opus"
                    ),

                    # フロントエンドSubagent
                    "frontend-agent": AgentDefinition(
                        description="フロントエンド開発専門家。Vite + React + TypeScriptを使用してUIを実装します。planning-agentが生成したAPI仕様に基づいてコンポーネントを開発します。",
                        prompt=f"""あなたはシニアフロントエンド開発者です。React、TypeScript、Tailwind CSSのエキスパートです。

【タスク】
{shared_dir}/ にある要件書とAPI仕様を読み込んで、Viteプロジェクトを実装してください。

【実装内容】
1. プロジェクト初期化
   - `npm create vite@latest frontend -- --template react-ts`
   - 必要なパッケージのインストール設定

2. ディレクトリ構成
   ```
   frontend/
   ├── src/
   │   ├── components/     # 再利用可能なコンポーネント
   │   ├── pages/          # ページコンポーネント
   │   ├── hooks/          # カスタムフック
   │   ├── services/
   │   │   └── api.ts     # API通信ロジック
   │   ├── types/          # TypeScript型定義
   │   ├── App.tsx
   │   └── main.tsx
   ├── package.json
   ├── vite.config.ts
   ├── tailwind.config.js
   └── tsconfig.json
   ```

3. 実装するコンポーネント
   - ページコンポーネント（API仕様のエンドポイントに対応）
   - 共通コンポーネント（Header, Navigation, Footer等）
   - フォームコンポーネント
   - リスト表示コンポーネント

4. API通信
   - axios または fetch を使用
   - API仕様に従ったエンドポイント呼び出し
   - エラーハンドリング

5. ルーティング
   - React Router v6 を使用
   - ページ遷移の実装

6. スタイリング
   - Tailwind CSS を使用
   - レスポンシブデザイン

【出力先】
{frontend_dir}/ にすべてのファイルを作成してください。

【重要】
- TypeScriptの型安全性を最大限活用してください
- コンポーネントは再利用可能な設計にしてください
- 本番環境で使用できる品質で実装してください
- package.jsonには必要な依存関係をすべて記載してください
""",
                        tools=["Write", "Edit", "Read", "Bash", "Glob"],
                        model="sonnet"
                    ),

                    # バックエンドSubagent
                    "backend-agent": AgentDefinition(
                        description="バックエンド開発専門家。FastAPIを使用してREST APIを実装します。planning-agentのAPI仕様書に厳密に従い、SQLiteデータベースと連携します。",
                        prompt=f"""あなたはシニアバックエンド開発者です。FastAPI、SQLAlchemy、Pydanticのエキスパートです。

【タスク】
{shared_dir}/ にあるAPI仕様とデータベーススキーマを読み込んで、FastAPIアプリケーションを実装してください。

【実装内容】
1. ディレクトリ構成
   ```
   backend/
   ├── app/
   │   ├── main.py           # FastAPIアプリケーション
   │   ├── models.py         # SQLAlchemyモデル
   │   ├── schemas.py        # Pydanticスキーマ
   │   ├── crud.py           # CRUD操作
   │   ├── database.py       # DB接続設定
   │   ├── auth.py           # 認証ロジック（JWT）
   │   └── routes/
   │       ├── __init__.py
   │       └── ... (各リソースのルート)
   ├── tests/
   │   └── test_main.py      # pytestテスト
   ├── requirements.txt
   ├── .env.example
   └── README.md
   ```

2. 実装する機能
   - API仕様に定義されたすべてのエンドポイント
   - CRUD操作（Create, Read, Update, Delete）
   - バリデーション（Pydantic）
   - エラーハンドリング
   - CORS設定（フロントエンドと連携）
   - ロギング

3. データベース
   - SQLite を使用
   - SQLAlchemy ORM
   - マイグレーション対応（Alembic）
   - 初期データ投入スクリプト

4. 認証（オプション）
   - JWT トークン認証
   - パスワードハッシュ化（bcrypt）

5. テスト
   - pytest でのユニットテスト
   - 主要エンドポイントのテストケース

【出力先】
{backend_dir}/ にすべてのファイルを作成してください。

【重要】
- API仕様に厳密に従ってください
- エラーハンドリングを適切に実装してください
- requirements.txtには必要なパッケージをすべて記載してください
- 環境変数は.env.exampleに記載してください
- 本番環境で使用できる品質で実装してください
""",
                        tools=["Write", "Edit", "Read", "Bash", "Glob"],
                        model="sonnet"
                    )
                }
            )
        ):
            # メッセージ処理
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(f"\n📢 統括Agent: {block.text}")
                    elif hasattr(block, "name"):
                        print(f"\n🔧 ツール実行: {block.name}")
            elif hasattr(message, "result"):
                print(f"\n✅ 完了: {message.result}\n")

        print(f"\n{'='*60}")
        print(f"✨ Webアプリケーション生成完了！")
        print(f"{'='*60}")
        print(f"📁 プロジェクト: {project_root}")
        print(f"📄 要件書: {shared_dir}/requirements.md")
        print(f"🎨 フロントエンド: {frontend_dir}/")
        print(f"⚙️  バックエンド: {backend_dir}/")
        print(f"\n【次のステップ】")
        print(f"1. フロントエンド起動: cd {frontend_dir} && npm install && npm run dev")
        print(f"2. バックエンド起動: cd {backend_dir} && pip install -r requirements.txt && uvicorn app.main:app --reload")
        print(f"3. Playwrightテスト: cd {frontend_dir} && npx playwright test")
        print(f"{'='*60}\n")

    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()


def main():
    """メイン関数"""
    if len(sys.argv) < 2:
        print("使用方法: python main.py \"作成したいアプリの説明\"")
        print("例: python main.py \"ToDoアプリを作って\"")
        sys.exit(1)

    user_request = " ".join(sys.argv[1:])
    asyncio.run(create_webapp(user_request))


if __name__ == "__main__":
    main()
