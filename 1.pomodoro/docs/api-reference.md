# API リファレンス

Pomodoro タイマー アプリケーションの REST API 仕様書です。

## エンドポイント一覧

| メソッド | パス | 説明 |
|---|---|---|
| `GET` | `/` | メインページを配信 |
| `GET` | `/api/settings` | タイマー設定を取得 |

---

## `GET /`

### 概要

ポモドーロタイマーのメインページを配信します。

### リクエスト

```http
GET / HTTP/1.1
Host: localhost:5000
````

### レスポンス

#### ステータスコード

- `200 OK` - 正常にページを返却

#### Content-Type

- `text/html; charset=utf-8`

#### レスポンスボディ

HTML テンプレート（`templates/index.html`）をレンダリングして返します。

テンプレート内に以下の設定値が埋め込まれます：

```javascript
const APP_SETTINGS = {
    work_duration: 25,    // 作業時間（分）
    short_break: 5,       // 短い休憩（分）
    long_break: 15,       // 長い休憩（分）
    rounds: 4             // ラウンド数
};
````

#### 実装詳細

- Flask Blueprint `main` でルーティング
- `routes.get_settings_from_config()` を使用して設定を取得
- `render_template()` で HTML を生成

---

## `GET /api/settings`

### 概要

現在のタイマー設定を JSON 形式で返却します。

### リクエスト

```http
GET /api/settings HTTP/1.1
Host: localhost:5000
````

### レスポンス

#### ステータスコード

- `200 OK` - 正常に設定を返却

#### Content-Type

- `application/json`

#### レスポンスボディ

```json
{
  "work_duration": 25,
  "short_break": 5,
  "long_break": 15,
  "rounds": 4
}
````

#### フィールド説明

| フィールド | 型 | 説明 |
|---|---|---|
| `work_duration` | `int` | 作業時間（分） |
| `short_break` | `int` | 短い休憩時間（分） |
| `long_break` | `int` | 長い休憩時間（分） |
| `rounds` | `int` | 長い休憩までのラウンド数 |

#### 実装詳細

- Flask の `config` オブジェクトから設定値を取得
- `jsonify()` で JSON レスポンスを生成
- `get_settings_from_config()` ヘルパー関数を使用

#### レスポンス例

```json
{
  "work_duration": 25,
  "short_break": 5,
  "long_break": 15,
  "rounds": 4
}
````

---

## エラーレスポンス

### `405 Method Not Allowed`

許可されていない HTTP メソッドでリクエストした場合に返却されます。

#### 例

```http
POST /api/settings HTTP/1.1
````

#### レスポンス

```http
HTTP/1.1 405 METHOD NOT ALLOWED
````

---

## 設定のカスタマイズ

設定値は `config.py` の設定クラスで管理されています。

### DefaultConfig（本番環境）

```python
class DefaultConfig:
    WORK_DURATION = 25
    SHORT_BREAK = 5
    LONG_BREAK = 15
    ROUNDS = 4
    TESTING = False
````

### TestConfig（テスト環境）

```python
class TestConfig(DefaultConfig):
    TESTING = True
    WORK_DURATION = 1
    SHORT_BREAK = 1
    LONG_BREAK = 1
    ROUNDS = 2
````

テスト環境では高速化のため時間を短縮しています。

---

## ヘルパー関数

### `get_settings_from_config(config)`

Flask の `config` オブジェクトから設定辞書を生成する純粋関数です。

#### パラメータ

- `config` (dict): Flask の config オブジェクト

#### 戻り値

```python
{
    "work_duration": int,
    "short_break": int,
    "long_break": int,
    "rounds": int
}
````

#### 実装

```python
def get_settings_from_config(config):
    """Flaskのconfigオブジェクトから設定辞書を生成する（純粋関数）"""
    return {
        "work_duration": config["WORK_DURATION"],
        "short_break": config["SHORT_BREAK"],
        "long_break": config["LONG_BREAK"],
        "rounds": config["ROUNDS"],
    }
````

この関数は Flask コンテキストに依存しないため、単体テスト可能です。
