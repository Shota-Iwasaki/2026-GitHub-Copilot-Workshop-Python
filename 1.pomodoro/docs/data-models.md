# データモデル仕様

Pomodoro タイマーアプリケーションで使用するデータモデルの詳細仕様です。

## 概要

このアプリケーションはステートレスなクライアントサイドアプリケーションであり、データベースを使用しません。状態はすべてブラウザのメモリ上で管理されます。

---

## 設定モデル（Settings）

### Python 側（config.py）

Flask の設定クラスとして定義されています。

#### DefaultConfig

```python
class DefaultConfig:
    """デフォルトのアプリケーション設定"""
    WORK_DURATION = 25      # 作業時間（分）
    SHORT_BREAK = 5         # 短い休憩時間（分）
    LONG_BREAK = 15         # 長い休憩時間（分）
    ROUNDS = 4              # 長い休憩までのラウンド数
    TESTING = False         # テストモードフラグ
````

#### TestConfig

```python
class TestConfig(DefaultConfig):
    """テスト用の設定"""
    TESTING = True
    WORK_DURATION = 1
    SHORT_BREAK = 1
    LONG_BREAK = 1
    ROUNDS = 2
````

### JSON 形式（API レスポンス）

`GET /api/settings` のレスポンス:

```json
{
  "work_duration": 25,
  "short_break": 5,
  "long_break": 15,
  "rounds": 4
}
````

#### フィールド詳細

| フィールド | 型 | 制約 | 説明 |
|---|---|---|---|
| `work_duration` | `integer` | > 0 | 作業時間（分） |
| `short_break` | `integer` | > 0 | 短い休憩時間（分） |
| `long_break` | `integer` | > 0 | 長い休憩時間（分） |
| `rounds` | `integer` | > 0 | 長い休憩に入るまでの作業ラウンド数 |

### JavaScript 側（APP_SETTINGS）

HTML テンプレート内で Python の設定値が JavaScript オブジェクトとして埋め込まれます。

```javascript
const APP_SETTINGS = {
    work_duration: 25,
    short_break: 5,
    long_break: 15,
    rounds: 4
};
````

---

## タイマー状態モデル（PomodoroTimer）

### クラス定義

```javascript
class PomodoroTimer {
  constructor(settings) {
    this.settings = { ... };
    this.currentMode = 'WORK';
    this.remainingSeconds = this.settings.work_duration * 60;
    this.totalSeconds = this.remainingSeconds;
    this.completedRounds = 0;
    this.isRunning = false;
    this._intervalId = null;
    this.onTick = null;
    this.onModeChange = null;
    this.onComplete = null;
  }
}
````

### プロパティ詳細

#### settings

**型**: `Object`

```javascript
{
  work_duration: number,    // 作業時間（分）
  short_break: number,      // 短い休憩（分）
  long_break: number,       // 長い休憩（分）
  rounds: number            // ラウンド数
}
````

**説明**: タイマーの基本設定値。コンストラクタで受け取り、デフォルト値でフォールバック。

---

#### currentMode

**型**: `'WORK' | 'SHORT_BREAK' | 'LONG_BREAK'`

**説明**: 現在のタイマーモード

| 値 | 説明 |
|---|---|
| `'WORK'` | 作業時間 |
| `'SHORT_BREAK'` | 短い休憩 |
| `'LONG_BREAK'` | 長い休憩 |

**初期値**: `'WORK'`

---

#### remainingSeconds

**型**: `number` (整数)

**説明**: 現在のモードの残り秒数

**範囲**: `0` 〜 `totalSeconds`

**初期値**: `settings.work_duration * 60`

---

#### totalSeconds

**型**: `number` (整数)

**説明**: 現在のモードの総秒数（進捗率計算用）

**更新タイミング**: モード切替時、リセット時

---

#### completedRounds

**型**: `number` (整数)

**説明**: 完了した作業ラウンド数

**範囲**: `0` 〜 `settings.rounds`

**初期値**: `0`

**更新ルール**:
- 作業モード完了時に +1
- 長い休憩完了後に 0 にリセット

---

#### isRunning

**型**: `boolean`

**説明**: タイマーが実行中かどうか

**初期値**: `false`

**変更メソッド**:
- `start()` → `true`
- `pause()` → `false`

---

#### _intervalId

**型**: `number | null`

**説明**: `setInterval()` の返り値。タイマー停止時に使用

**プライベート変数**: 外部から直接アクセス不可

---

#### onTick

**型**: `Function | null`

**シグネチャ**: `(timer: PomodoroTimer) => void`

**説明**: 1 秒ごとに呼び出されるコールバック

**使用例**:
```javascript
timer.onTick = function(t) {
  console.log(t.getDisplayTime());
};
````

---

#### onModeChange

**型**: `Function | null`

**シグネチャ**: `(timer: PomodoroTimer) => void`

**説明**: モード切替時に呼び出されるコールバック

**使用例**:
```javascript
timer.onModeChange = function(t) {
  console.log('Mode changed to:', t.currentMode);
};
````

---

#### onComplete

**型**: `Function | null`

**シグネチャ**: `(timer: PomodoroTimer) => void`

**説明**: 全ラウンド完了時のコールバック（現在未使用）

---

## メソッド仕様

### インスタンスメソッド

#### `start()`

タイマーを開始します。

**戻り値**: `void`

**副作用**:
- `isRunning` → `true`
- `setInterval()` で 1 秒ごとに `tick()` を実行

---

#### `pause()`

タイマーを一時停止します。

**戻り値**: `void`

**副作用**:
- `isRunning` → `false`
- `clearInterval(_intervalId)` でタイマー停止

---

#### `reset()`

現在のモードの初期時間に戻します。

**戻り値**: `void`

**副作用**:
- タイマーを一時停止
- `remainingSeconds` を現在のモードの総秒数にリセット
- `onTick` コールバックを呼び出し

---

#### `tick()`

1 秒進めます（内部メソッド）。

**戻り値**: `void`

**副作用**:
- `remainingSeconds` を -1
- `onTick` コールバックを呼び出し
- 0 秒になったら `pause()` して `nextMode()` を呼び出し

---

#### `nextMode()`

次のモードへ自動遷移します。

**遷移ルール**:

```
WORK → (completedRounds < rounds) ? SHORT_BREAK : LONG_BREAK
SHORT_BREAK → WORK
LONG_BREAK → WORK (completedRounds を 0 にリセット)
````

**戻り値**: `void`

**副作用**:
- `currentMode` を更新
- `completedRounds` を更新（WORK 完了時に +1）
- `remainingSeconds` と `totalSeconds` をリセット
- `onModeChange` と `onTick` コールバックを呼び出し

---

#### `switchMode(mode)`

指定モードに手動切替します。

**パラメータ**:
- `mode` (`'WORK' | 'SHORT_BREAK' | 'LONG_BREAK'`)

**戻り値**: `void`

**副作用**:
- タイマーを一時停止
- `currentMode` を更新
- `remainingSeconds` と `totalSeconds` をリセット
- `onModeChange` と `onTick` コールバックを呼び出し

---

#### `getDisplayTime()`

残り時間を `MM:SS` 形式で返します。

**戻り値**: `string` (例: `"25:00"`, `"04:37"`)

**実装**:
```javascript
getDisplayTime() {
  const minutes = Math.floor(this.remainingSeconds / 60);
  const seconds = this.remainingSeconds % 60;
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}
````

---

#### `getProgress()`

進捗率を 0〜1 の値で返します。

**戻り値**: `number` (0 = 完了、1 = 開始時)

**実装**:
```javascript
getProgress() {
  if (this.totalSeconds === 0) return 0;
  return this.remainingSeconds / this.totalSeconds;
}
````

---

#### `_getDuration(mode)` (プライベート)

モード名からデュレーション（秒）を返します。

**パラメータ**:
- `mode` (`'WORK' | 'SHORT_BREAK' | 'LONG_BREAK'`)

**戻り値**: `number` (秒数)

**実装**:
```javascript
_getDuration(mode) {
  switch (mode) {
    case 'WORK':        return this.settings.work_duration * 60;
    case 'SHORT_BREAK': return this.settings.short_break * 60;
    case 'LONG_BREAK':  return this.settings.long_break * 60;
    default:            return this.settings.work_duration * 60;
  }
}
````

---

### 静的メソッド

#### `PomodoroTimer.getModeLabel(mode)`

モード名を日本語ラベルに変換します。

**パラメータ**:
- `mode` (`'WORK' | 'SHORT_BREAK' | 'LONG_BREAK'`)

**戻り値**: `string`

**マッピング**:

| モード | ラベル |
|---|---|
| `'WORK'` | `"作業"` |
| `'SHORT_BREAK'` | `"短い休憩"` |
| `'LONG_BREAK'` | `"長い休憩"` |

---

## UI 状態モデル

### セッションドット

UI では `completedRounds` に基づいてドット表示を更新します。

```javascript
function createSessionDots() {
  sessionIndicator.innerHTML = '';
  for (let i = 0; i < timer.settings.rounds; i++) {
    const dot = document.createElement('span');
    dot.className = 'session-dot';
    if (i < timer.completedRounds) {
      dot.classList.add('completed');
    }
    sessionIndicator.appendChild(dot);
  }
}
````

**HTML 出力例**（4 ラウンド、2 完了）:
```html
<div class="session-indicator">
  <span class="session-dot completed"></span>
  <span class="session-dot completed"></span>
  <span class="session-dot"></span>
  <span class="session-dot"></span>
</div>
````

---

## データフローダイアグラム

### 初期化フロー

```
config.py (Python)
  ↓
routes.get_settings_from_config()
  ↓
JSON { work_duration, short_break, long_break, rounds }
  ↓
HTML template (APP_SETTINGS として埋め込み)
  ↓
ui.js: new PomodoroTimer(APP_SETTINGS)
  ↓
timer.js: PomodoroTimer インスタンス
````

### タイマー実行フロー

```
User clicks "開始"
  ↓
ui.js: timer.start()
  ↓
timer.js: setInterval(() => tick(), 1000)
  ↓
Every 1 second:
  timer.tick()
  → remainingSeconds--
  → onTick(this)
  → ui.js: updateProgress() & updateDisplay()
  ↓
When remainingSeconds == 0:
  timer.nextMode()
  → onModeChange(this)
  → ui.js: updateTheme() & updateSessionDots()
````

---

## 型定義（TypeScript 風の疑似コード）

```typescript
// Settings型
interface Settings {
  work_duration: number;
  short_break: number;
  long_break: number;
  rounds: number;
}

// Mode型
type Mode = 'WORK' | 'SHORT_BREAK' | 'LONG_BREAK';

// PomodoroTimer型
class PomodoroTimer {
  settings: Settings;
  currentMode: Mode;
  remainingSeconds: number;
  totalSeconds: number;
  completedRounds: number;
  isRunning: boolean;
  private _intervalId: number | null;
  onTick: ((timer: PomodoroTimer) => void) | null;
  onModeChange: ((timer: PomodoroTimer) => void) | null;
  onComplete: ((timer: PomodoroTimer) => void) | null;
  
  constructor(settings: Settings);
  start(): void;
  pause(): void;
  reset(): void;
  tick(): void;
  nextMode(): void;
  switchMode(mode: Mode): void;
  getDisplayTime(): string;
  getProgress(): number;
  private _getDuration(mode: Mode): number;
  static getModeLabel(mode: Mode): string;
}
````

---

## バリデーション

現在、設定値のバリデーションは実装されていません。将来的な POST API 実装時には以下が必要です:

```python
def validate_settings(data):
    """設定値のバリデーション"""
    required = ['work_duration', 'short_break', 'long_break', 'rounds']
    
    for key in required:
        if key not in data:
            raise ValueError(f"Missing required field: {key}")
        if not isinstance(data[key], int):
            raise ValueError(f"{key} must be an integer")
        if data[key] <= 0:
            raise ValueError(f"{key} must be positive")
    
    return True
````

---

## まとめ

- **設定モデル**: Python Config クラス → JSON → JavaScript オブジェクト
- **状態モデル**: JavaScript `PomodoroTimer` クラスでメモリ上に管理
- **永続化**: なし（将来的に localStorage で実装可能）
- **型安全性**: 現在なし（TypeScript 導入で改善可能）
