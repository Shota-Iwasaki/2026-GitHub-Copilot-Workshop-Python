# アーキテクチャドキュメント

Pomodoro タイマー Web アプリケーションの実装アーキテクチャです。

## システム構成

### 技術スタック

| レイヤー | 技術 |
|---|---|
| **バックエンド** | Flask 3.0+ (Python) |
| **フロントエンド** | Vanilla JavaScript (ES6+) |
| **スタイリング** | CSS3 (CSS Variables) |
| **テスト** | pytest 8.0+ |

### ディレクトリ構成

```
1.pomodoro/
├── app.py                  # Flask Application Factory
├── config.py               # 設定クラス定義
├── routes.py               # ルーティング（Blueprint）
├── requirements.txt        # Python 依存パッケージ
├── architecture.md         # 設計ドキュメント
├── features.md            # 機能仕様
├── plan.md                # 実装計画
├── pomodoro.png           # UI モックアップ
├── static/
│   ├── css/
│   │   └── style.css      # アプリケーションスタイル
│   └── js/
│       ├── timer.js       # タイマーロジック（Pure JavaScript）
│       └── ui.js          # DOM 操作・UI 連携
├── templates/
│   └── index.html         # メインページテンプレート
└── tests/
    ├── __init__.py
    ├── conftest.py        # pytest フィクスチャ
    ├── test_config.py     # 設定クラスのテスト
    └── test_routes.py     # ルーティングのテスト
````

---

## アーキテクチャパターン

### 1. Application Factory パターン（Flask）

**目的**: テストごとに異なる設定でアプリケーションインスタンスを生成できるようにする

#### 実装（app.py）

```python
from flask import Flask
from config import DefaultConfig

def create_app(config=None):
    """Application Factoryパターンによるアプリ生成"""
    app = Flask(__name__)
    app.config.from_object(config or DefaultConfig)
    
    from routes import bp
    app.register_blueprint(bp)
    
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)
````

#### メリット

- テスト時に `create_app(TestConfig)` で独立した環境を構築
- 本番・開発・テスト環境を設定クラスで切り替え可能
- グローバル状態を排除し、テストの独立性を確保

---

### 2. Blueprint による責務分離

**目的**: ルーティング定義をアプリケーションファクトリから分離し、テスト容易性を向上

#### 実装（routes.py）

```python
from flask import Blueprint, render_template, jsonify, current_app

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    """メインページを配信する"""
    settings = get_settings_from_config(current_app.config)
    return render_template("index.html", settings=settings)

@bp.route("/api/settings", methods=["GET"])
def api_settings():
    """現在のタイマー設定をJSON形式で返す"""
    settings = get_settings_from_config(current_app.config)
    return jsonify(settings)

def get_settings_from_config(config):
    """Flaskのconfigオブジェクトから設定辞書を生成する（純粋関数）"""
    return {
        "work_duration": config["WORK_DURATION"],
        "short_break": config["SHORT_BREAK"],
        "long_break": config["LONG_BREAK"],
        "rounds": config["ROUNDS"],
    }
````

#### メリット

- ルート定義を独立したモジュールで管理
- `get_settings_from_config()` を純粋関数として切り出し、単体テスト可能
- Blueprint のモジュール化により、将来的な API 拡張が容易

---

### 3. 設定管理パターン

**目的**: 環境ごとに異なる設定値を型安全に管理

#### 実装（config.py）

```python
class DefaultConfig:
    """デフォルトのアプリケーション設定"""
    WORK_DURATION = 25
    SHORT_BREAK = 5
    LONG_BREAK = 15
    ROUNDS = 4
    TESTING = False

class TestConfig(DefaultConfig):
    """テスト用の設定"""
    TESTING = True
    WORK_DURATION = 1
    SHORT_BREAK = 1
    LONG_BREAK = 1
    ROUNDS = 2
````

#### メリット

- グローバル変数ではなくクラスベースの設定管理
- `TestConfig` は継承により DRY を維持
- テスト実行時間を短縮（時間値を 1 分に設定）

---

### 4. フロントエンド: ロジックと UI の分離

**目的**: タイマーロジックを DOM から独立させ、テスト可能性を確保

#### timer.js — 純粋なビジネスロジック

```javascript
class PomodoroTimer {
  constructor(settings) {
    this.settings = { /* ... */ };
    this.currentMode = 'WORK';
    this.remainingSeconds = this.settings.work_duration * 60;
    this.isRunning = false;
    // コールバック
    this.onTick = null;
    this.onModeChange = null;
  }
  
  start() { /* ... */ }
  pause() { /* ... */ }
  reset() { /* ... */ }
  tick() { /* ... */ }
  nextMode() { /* ... */ }
  switchMode(mode) { /* ... */ }
  getDisplayTime() { /* ... */ }
  getProgress() { /* ... */ }
}
````

**特徴**:

- DOM 操作を含まない
- `onTick`, `onModeChange` コールバックで外部に通知
- Node.js 環境で単体テスト可能（将来的に Jest で実装可能）

#### ui.js — DOM 操作とイベントバインド

```javascript
(function () {
  'use strict';
  
  // DOM要素の取得
  const timerText = document.getElementById('timer-text');
  const btnStart = document.getElementById('btn-start');
  const progressCircle = document.querySelector('.progress-ring__circle');
  
  // タイマー初期化
  const timer = new PomodoroTimer(APP_SETTINGS);
  
  // コールバック登録
  timer.onTick = function (t) {
    timerText.textContent = t.getDisplayTime();
    updateProgress(t.getProgress());
  };
  
  timer.onModeChange = function (t) {
    updateTheme(t.currentMode);
    updateActiveModeTab(t.currentMode);
    updateSessionDots();
  };
  
  // イベントリスナー
  btnStart.addEventListener('click', function () {
    timer.isRunning ? timer.pause() : timer.start();
    updateStartButton();
  });
})();
````

**特徴**:

- `PomodoroTimer` インスタンスのライフサイクルを管理
- DOM 更新とイベント処理のみを担当
- IIFE（即時実行関数）でグローバルスコープを汚染しない

---

## 状態管理

### タイマーの状態遷移

```
初期状態: WORK (25分)
  ↓ カウントダウン終了
SHORT_BREAK (5分)
  ↓ カウントダウン終了
WORK (25分) ... 4ラウンド繰り返し
  ↓ 4ラウンド完了
LONG_BREAK (15分)
  ↓ カウントダウン終了
WORK (25分) ← 1ラウンド目に戻る
````

### モードの種類

| モード | デフォルト時間 | 説明 |
|---|---|---|
| `WORK` | 25 分 | 作業時間 |
| `SHORT_BREAK` | 5 分 | 短い休憩 |
| `LONG_BREAK` | 15 分 | 長い休憩（4ラウンド後） |

### 状態変数（timer.js）

```javascript
{
  currentMode: 'WORK' | 'SHORT_BREAK' | 'LONG_BREAK',
  remainingSeconds: number,    // 残り秒数
  totalSeconds: number,        // モードの総秒数
  completedRounds: number,     // 完了したラウンド数
  isRunning: boolean           // タイマー実行中か
}
````

---

## UI コンポーネント

### コンポーネント一覧

| コンポーネント | 説明 | DOM 要素 |
|---|---|---|
| **タイマー表示** | `MM:SS` 形式のカウントダウン | `#timer-text` |
| **プログレスリング** | SVG による円形進捗表示 | `.progress-ring__circle` |
| **モード切替タブ** | 作業/休憩モードの手動切替 | `.mode-tab` |
| **操作ボタン** | 開始・一時停止・リセット | `#btn-start`, `#btn-reset` |
| **セッションドット** | 完了ラウンドのインジケーター | `.session-dot` |

### SVG プログレスリングの実装

```javascript
const RADIUS = 100;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;
progressCircle.style.strokeDasharray = `${CIRCUMFERENCE}`;

function updateProgress(progress) {
  const offset = CIRCUMFERENCE * (1 - progress);
  progressCircle.style.strokeDashoffset = offset;
}
````

- `stroke-dashoffset` を操作して進捗を視覚化
- `progress` は 0〜1 の値（0 = 完了、1 = 開始時）

---

## CSS 設計

### CSS Variables によるテーマ管理

```css
:root {
    --color-work: #e74c3c;
    --color-work-bg: #fdf2f2;
    --color-short-break: #27ae60;
    --color-short-break-bg: #f0faf4;
    --color-long-break: #2980b9;
    --color-long-break-bg: #eef6fc;
    --color-current: var(--color-work);
    --color-current-bg: var(--color-work-bg);
}
````

#### テーマ切替（ui.js）

```javascript
function updateTheme(mode) {
  const root = document.documentElement;
  root.style.setProperty('--color-current', themes[mode].color);
  root.style.setProperty('--color-current-bg', themes[mode].bg);
}
````

### レスポンシブデザイン

- `max-width: 400px` でカード型レイアウト
- `@media (max-width: 480px)` でモバイル対応
- フルスクリーン表示に切り替え（`min-height: 100vh`）

---

## テスト戦略

### テストツール

- **pytest**: Flask API とビジネスロジックのテスト
- **Flask test_client()**: HTTP リクエストのシミュレーション

### テストフィクスチャ（conftest.py）

```python
@pytest.fixture
def app():
    """テスト用Flaskアプリを生成"""
    app = create_app(TestConfig)
    yield app

@pytest.fixture
def client(app):
    """テストクライアントを生成"""
    return app.test_client()
````

### テスト構成

#### 1. 設定クラスのテスト（test_config.py）

- `DefaultConfig` の値が正しいか
- `TestConfig` が `DefaultConfig` を継承しているか
- Application Factory が正しく動作するか

#### 2. ルーティングのテスト（test_routes.py）

- `GET /` が 200 を返し、HTML を含むか
- `GET /api/settings` が正しい JSON を返すか
- `get_settings_from_config()` が正しい辞書を生成するか

### テスト実行

```bash
pytest tests/
````

---

## データフロー

### ページ読み込み時

```
1. ユーザーが GET / をリクエスト
   ↓
2. Flask が routes.index() を実行
   ↓
3. get_settings_from_config(current_app.config) で設定取得
   ↓
4. render_template("index.html", settings=settings) で HTML 生成
   ↓
5. HTML 内に APP_SETTINGS として設定を埋め込み
   ↓
6. ブラウザで ui.js が実行され、new PomodoroTimer(APP_SETTINGS) でタイマー初期化
````

### タイマー動作時

```
1. ユーザーが「開始」ボタンをクリック
   ↓
2. ui.js が timer.start() を呼び出し
   ↓
3. timer.js が setInterval() でカウントダウン開始
   ↓
4. 1 秒ごとに timer.tick() が実行され、onTick コールバックを呼び出し
   ↓
5. ui.js が timerText.textContent と progressCircle.style を更新
   ↓
6. カウントダウンが 0 になると timer.nextMode() が実行
   ↓
7. onModeChange コールバックで ui.js がテーマとタブを更新
````

---

## 拡張性

### 将来的な機能拡張

1. **設定の永続化**: localStorage または Cookie で設定を保存
2. **統計機能**: 完了セッション数の記録・可視化
3. **通知機能**: Web Notification API によるデスクトップ通知
4. **音声通知**: モード切替時のサウンド再生
5. **ダークモード**: CSS Variables でテーマ切替

### API 拡張の例

```python
@bp.route("/api/settings", methods=["POST"])
def update_settings():
    """設定を更新する"""
    data = request.get_json()
    # バリデーション & 永続化処理
    return jsonify({"status": "success"})
````

---

## セキュリティ考慮事項

- **XSS 対策**: Flask の `render_template()` は自動エスケープ
- **CSRF 対策**: 現在は GET のみのため不要（POST 実装時に Flask-WTF を検討）
- **入力検証**: 将来的な POST API では入力バリデーション必須

---

## パフォーマンス

- **クライアントサイドタイマー**: サーバーへの往復遅延なし
- **静的ファイルキャッシュ**: CSS/JS は静的ファイルとして配信
- **軽量実装**: 外部ライブラリ不使用（Vanilla JavaScript）

---

## まとめ

このアーキテクチャの特徴:

1. **テスト容易性**: Application Factory + Blueprint + 純粋関数の分離
2. **保守性**: ロジックと UI の明確な分離
3. **拡張性**: モジュール化された設計
4. **シンプルさ**: 外部依存を最小化（Flask + Vanilla JS のみ）
