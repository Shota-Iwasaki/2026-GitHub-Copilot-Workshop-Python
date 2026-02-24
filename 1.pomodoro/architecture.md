# ポモドーロタイマー Webアプリケーション アーキテクチャ

## ディレクトリ構成

```
1.pomodoro/
├── app.py                  # Flaskアプリ生成（Application Factory）
├── config.py               # アプリ設定・デフォルト値
├── models.py               # ポモドーロ設定のデータモデル
├── routes.py               # ルーティング定義（Blueprint）
├── requirements.txt        # Python依存パッケージ
├── architecture.md         # 本ドキュメント
├── tests/
│   ├── __init__.py
│   ├── test_routes.py      # APIルートのテスト
│   ├── test_models.py      # モデルのテスト
│   └── test_timer.js       # JavaScriptタイマーロジックのテスト（任意）
├── static/
│   ├── css/
│   │   └── style.css       # UIスタイル
│   └── js/
│       ├── timer.js         # 純粋なタイマーロジック（状態遷移・時間計算）
│       └── ui.js            # DOM操作・イベントバインド
└── templates/
    └── index.html           # メインページテンプレート
```

## レイヤー設計

| レイヤー | 役割 | 技術 |
|---|---|---|
| **フロントエンド** | タイマー表示・操作UI、カウントダウン処理 | HTML / CSS / vanilla JavaScript |
| **バックエンド** | ページ配信、設定API | Flask（Application Factory パターン） |
| **状態管理** | タイマーの残り時間・モード切替 | JavaScript（クライアントサイド） |

## 設計方針

### 1. Application Factory パターン（Flask）

テストごとに異なる設定でアプリを生成できるよう、`create_app()` ファクトリ関数を使用する。

```python
# app.py
from flask import Flask
from config import DefaultConfig

def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(config or DefaultConfig)

    from routes import bp
    app.register_blueprint(bp)

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
```

### 2. 設定管理（config.py）

グローバル変数ではなく、設定クラスで管理する。テスト用設定も専用クラスで定義する。

```python
# config.py
class DefaultConfig:
    WORK_DURATION = 25
    SHORT_BREAK = 5
    LONG_BREAK = 15
    ROUNDS = 4
    TESTING = False

class TestConfig(DefaultConfig):
    TESTING = True
    WORK_DURATION = 1  # テスト用に短い値
```

### 3. ルーティング（routes.py — Blueprint 分離）

ルート定義を Blueprint として `app.py` から分離し、テスト容易性を向上させる。

```python
# routes.py
from flask import Blueprint, render_template, jsonify, request, current_app

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    settings = get_settings_from_config(current_app.config)
    return render_template("index.html", settings=settings)

@bp.route("/api/settings", methods=["GET"])
def api_settings():
    return jsonify(get_settings_from_config(current_app.config))

def get_settings_from_config(config):
    return {
        "work_duration": config["WORK_DURATION"],
        "short_break": config["SHORT_BREAK"],
        "long_break": config["LONG_BREAK"],
        "rounds": config["ROUNDS"],
    }
```

### 4. タイマーロジックはクライアントサイド（JavaScript）

- カウントダウンは `setInterval` でブラウザ側で処理（サーバーへの往復遅延を回避）
- 状態（作業中 / 短い休憩 / 長い休憩）を JavaScript で管理
- 通知は `Notification API` や音声で実現

### 5. JavaScript のロジックとUIの分離

テスト可能性を確保するため、タイマーロジックとDOM操作を分離する。

**timer.js — 純粋ロジック（DOM依存なし）**

```javascript
class PomodoroTimer {
  constructor(settings) {
    this.settings = settings;
    this.currentMode = 'WORK';
    this.remainingSeconds = settings.work_duration * 60;
    this.completedRounds = 0;
    this.isRunning = false;
  }

  tick() {
    if (!this.isRunning || this.remainingSeconds <= 0) return;
    this.remainingSeconds--;
    if (this.remainingSeconds === 0) {
      return this.nextMode();
    }
    return { mode: this.currentMode, remaining: this.remainingSeconds };
  }

  nextMode() { /* 状態遷移ロジック */ }
  getDisplayTime() { /* MM:SS形式に変換 */ }
}
```

**ui.js — DOM操作・イベントバインド**

`PomodoroTimer` のインスタンスを受け取り、画面描画とユーザー操作を担当する。

## タイマーの状態遷移

```
作業（25分）→ 短い休憩（5分）→ 作業 → 短い休憩 → ... → 4セット目後 → 長い休憩（15分）→ 繰り返し
```

JavaScript 側で以下の状態を管理：

```javascript
const MODES = {
  WORK:        { label: '作業',     duration: 25 * 60 },
  SHORT_BREAK: { label: '短い休憩', duration: 5 * 60 },
  LONG_BREAK:  { label: '長い休憩', duration: 15 * 60 }
};
```

## UIコンポーネント構成

| コンポーネント | 説明 |
|---|---|
| **タイマー表示** | 円形プログレス + カウントダウン数字（`MM:SS`） |
| **モード表示** | 現在のモード（作業/休憩）をタブ or ラベルで表示 |
| **操作ボタン** | 開始 / 一時停止 / リセット |
| **セッション表示** | 完了したポモドーロ数のインジケーター |
| **設定パネル** | 作業時間・休憩時間の変更（オプション） |

## CSS設計

- CSS変数でモードごとのテーマカラーを切替（作業=赤系、休憩=緑/青系）
- レスポンシブ対応（`max-width` + `margin: auto` のセンタリングレイアウト）
- タイマーの円形プログレスバーは `SVG circle` + `stroke-dashoffset` で実装

## テスト方針

### テストツール

| 対象 | ツール |
|---|---|
| Flask API | `pytest` + Flask の `test_client()` |
| Python ユニット | `pytest` |
| JS タイマーロジック | `Jest`（Node.js 環境、任意） |

### テスト設計のポイント

| 観点 | 設計 |
|---|---|
| **アプリ生成** | `create_app(TestConfig)` で毎回独立したテスト用アプリを生成 |
| **設定管理** | `config.py` のクラスで管理し、テスト間の状態共有を排除 |
| **ルーティング** | Blueprint 分離により、ルート単体のテストが容易 |
| **ビジネスロジック** | `get_settings_from_config()` 等を純粋関数として切り出し、Flask コンテキストなしでテスト可能 |
| **JS タイマー** | `timer.js` は DOM 非依存のクラスとして設計し、Node.js 環境で単体テスト可能 |

## 実装の進め方（推奨順序）

1. **Flask 基盤** — `app.py`（Factory）+ `config.py` + `routes.py`（Blueprint）でページ表示
2. **タイマーUI** — HTML/CSS でカウントダウン表示と操作ボタンを作成
3. **タイマーロジック** — `timer.js` でカウントダウン・状態遷移を実装
4. **UI連携** — `ui.js` で DOM 操作と `timer.js` を接続
5. **スタイリング** — モード別カラー、円形プログレス、アニメーション
6. **通知・音声** — セッション切替時の通知機能
7. **テスト** — pytest による API テスト、Jest による JS ロジックテスト
8. **設定API** — 時間カスタマイズの API 連携（オプション）
