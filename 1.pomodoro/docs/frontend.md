# フロントエンド開発ドキュメント

Pomodoro タイマーのフロントエンド実装の詳細仕様です。

## 概要

- **技術**: Vanilla JavaScript (ES6+)
- **スタイリング**: CSS3 (CSS Variables)
- **ライブラリ**: なし（外部依存ゼロ）
- **ファイル構成**:
  - `static/js/timer.js` - タイマーロジック
  - `static/js/ui.js` - DOM 操作・UI 連携
  - `static/css/style.css` - スタイル定義
  - `templates/index.html` - HTML テンプレート

---

## JavaScript モジュール構成

### 1. timer.js — タイマーロジック

**役割**: DOM に依存しない純粋なタイマーロジック

#### クラス: PomodoroTimer

```javascript
class PomodoroTimer {
  constructor(settings) { /* ... */ }
  
  // タイマー制御
  start()              // タイマー開始
  pause()              // 一時停止
  reset()              // 現在モードの初期時間にリセット
  
  // 状態管理
  tick()               // 1秒進める（内部メソッド）
  nextMode()           // 次のモードへ自動遷移
  switchMode(mode)     // 指定モードへ手動切替
  
  // 値の取得
  getDisplayTime()     // "MM:SS" 形式の残り時間
  getProgress()        // 進捗率（0〜1）
  
  // ヘルパー
  _getDuration(mode)   // モードからデュレーション（秒）を取得
  static getModeLabel(mode)  // モード名の日本語ラベル
}
````

#### プロパティ

| プロパティ | 型 | 説明 |
|---|---|---|
| `settings` | `Object` | タイマー設定値 |
| `currentMode` | `string` | 現在のモード (`'WORK'`, `'SHORT_BREAK'`, `'LONG_BREAK'`) |
| `remainingSeconds` | `number` | 残り秒数 |
| `totalSeconds` | `number` | モードの総秒数（進捗率計算用） |
| `completedRounds` | `number` | 完了した作業ラウンド数 |
| `isRunning` | `boolean` | タイマー実行中フラグ |
| `_intervalId` | `number\|null` | setInterval の ID |
| `onTick` | `Function\|null` | 1秒ごとのコールバック |
| `onModeChange` | `Function\|null` | モード切替時のコールバック |
| `onComplete` | `Function\|null` | 全ラウンド完了時のコールバック（未使用） |

#### コールバック設計

**onTick(timer)**

1 秒ごとに呼び出されます。UI の更新に使用します。

```javascript
timer.onTick = function(t) {
  timerText.textContent = t.getDisplayTime();
  updateProgress(t.getProgress());
};
````

**onModeChange(timer)**

モード切替時に呼び出されます。テーマ変更やタブ更新に使用します。

```javascript
timer.onModeChange = function(t) {
  updateTheme(t.currentMode);
  updateActiveModeTab(t.currentMode);
  updateSessionDots();
};
````

#### メソッド詳細

**start()**

タイマーを開始します。既に実行中の場合は何もしません。

```javascript
start() {
  if (this.isRunning) return;
  this.isRunning = true;
  this._intervalId = setInterval(() => this.tick(), 1000);
}
````

**pause()**

タイマーを一時停止します。`clearInterval()` でタイマーを停止します。

```javascript
pause() {
  this.isRunning = false;
  if (this._intervalId) {
    clearInterval(this._intervalId);
    this._intervalId = null;
  }
}
````

**reset()**

現在のモードの初期時間に戻します。タイマーは停止状態になります。

```javascript
reset() {
  this.pause();
  this.remainingSeconds = this._getDuration(this.currentMode);
  this.totalSeconds = this.remainingSeconds;
  if (this.onTick) this.onTick(this);
}
````

**tick()**

1 秒進めます。残り 0 秒になると自動的に次のモードへ遷移します。

```javascript
tick() {
  if (!this.isRunning || this.remainingSeconds <= 0) return;
  this.remainingSeconds--;
  if (this.onTick) this.onTick(this);
  if (this.remainingSeconds === 0) {
    this.pause();
    this.nextMode();
  }
}
````

**nextMode()**

次のモードへ自動遷移します。

遷移ルール:
- `WORK` → `completedRounds >= rounds` なら `LONG_BREAK`、そうでなければ `SHORT_BREAK`
- `SHORT_BREAK` → `WORK`
- `LONG_BREAK` → `WORK` (ラウンドカウントをリセット)

```javascript
nextMode() {
  if (this.currentMode === 'WORK') {
    this.completedRounds++;
    if (this.completedRounds >= this.settings.rounds) {
      this.currentMode = 'LONG_BREAK';
    } else {
      this.currentMode = 'SHORT_BREAK';
    }
  } else if (this.currentMode === 'LONG_BREAK') {
    this.completedRounds = 0;
    this.currentMode = 'WORK';
  } else {
    this.currentMode = 'WORK';
  }
  
  this.remainingSeconds = this._getDuration(this.currentMode);
  this.totalSeconds = this.remainingSeconds;
  if (this.onModeChange) this.onModeChange(this);
  if (this.onTick) this.onTick(this);
}
````

**switchMode(mode)**

指定モードに手動切替します（モードタブクリック時に使用）。

```javascript
switchMode(mode) {
  this.pause();
  this.currentMode = mode;
  this.remainingSeconds = this._getDuration(mode);
  this.totalSeconds = this.remainingSeconds;
  if (this.onModeChange) this.onModeChange(this);
  if (this.onTick) this.onTick(this);
}
````

**getDisplayTime()**

残り時間を `MM:SS` 形式で返します。

```javascript
getDisplayTime() {
  const minutes = Math.floor(this.remainingSeconds / 60);
  const seconds = this.remainingSeconds % 60;
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}
````

**getProgress()**

進捗率を 0〜1 で返します（0 = 完了、1 = 開始時）。

```javascript
getProgress() {
  if (this.totalSeconds === 0) return 0;
  return this.remainingSeconds / this.totalSeconds;
}
````

---

### 2. ui.js — DOM 操作・UI 連携

**役割**: `PomodoroTimer` と DOM を接続し、ユーザー操作を処理

#### IIFE パターン

グローバルスコープを汚染しないように即時実行関数で包んでいます。

```javascript
(function () {
  'use strict';
  // ... すべての処理
})();
````

#### DOM 要素の参照

```javascript
const timerText = document.getElementById('timer-text');
const btnStart = document.getElementById('btn-start');
const btnReset = document.getElementById('btn-reset');
const sessionIndicator = document.getElementById('session-indicator');
const modeTabs = document.querySelectorAll('.mode-tab');
const progressCircle = document.querySelector('.progress-ring__circle');
````

#### SVG プログレスリングの初期化

```javascript
const RADIUS = 100;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;
progressCircle.style.strokeDasharray = `${CIRCUMFERENCE}`;
progressCircle.style.strokeDashoffset = '0';
````

#### タイマー初期化とコールバック登録

```javascript
const timer = new PomodoroTimer(APP_SETTINGS);

timer.onTick = function (t) {
  timerText.textContent = t.getDisplayTime();
  updateProgress(t.getProgress());
};

timer.onModeChange = function (t) {
  updateTheme(t.currentMode);
  updateActiveModeTab(t.currentMode);
  updateSessionDots();
  updateStartButton();
};
````

#### イベントリスナー

**開始/一時停止ボタン**

```javascript
btnStart.addEventListener('click', function () {
  if (timer.isRunning) {
    timer.pause();
  } else {
    timer.start();
  }
  updateStartButton();
});
````

**リセットボタン**

```javascript
btnReset.addEventListener('click', function () {
  timer.reset();
  updateStartButton();
});
````

**モードタブ切替**

```javascript
modeTabs.forEach(function (tab) {
  tab.addEventListener('click', function () {
    const mode = this.dataset.mode;
    timer.switchMode(mode);
    updateActiveModeTab(mode);
    updateStartButton();
  });
});
````

#### UI 更新ヘルパー関数

**updateStartButton()**

ボタンのラベルを「開始」⇔「一時停止」で切り替えます。

```javascript
function updateStartButton() {
  btnStart.textContent = timer.isRunning ? '一時停止' : '開始';
}
````

**updateProgress(progress)**

SVG の `stroke-dashoffset` を操作してプログレスリングを更新します。

```javascript
function updateProgress(progress) {
  const offset = CIRCUMFERENCE * (1 - progress);
  progressCircle.style.strokeDashoffset = offset;
}
````

**updateActiveModeTab(mode)**

現在のモードに対応するタブに `active` クラスを付与します。

```javascript
function updateActiveModeTab(mode) {
  modeTabs.forEach(function (tab) {
    tab.classList.toggle('active', tab.dataset.mode === mode);
  });
}
````

**updateTheme(mode)**

CSS Variables を変更してテーマカラーを切り替えます。

```javascript
function updateTheme(mode) {
  const root = document.documentElement;
  const themes = {
    WORK: {
      color: 'var(--color-work)',
      bg: 'var(--color-work-bg)',
    },
    SHORT_BREAK: {
      color: 'var(--color-short-break)',
      bg: 'var(--color-short-break-bg)',
    },
    LONG_BREAK: {
      color: 'var(--color-long-break)',
      bg: 'var(--color-long-break-bg)',
    },
  };
  const theme = themes[mode] || themes.WORK;
  root.style.setProperty('--color-current', theme.color);
  root.style.setProperty('--color-current-bg', theme.bg);
}
````

**createSessionDots()**

ラウンド数に応じたセッションドットを生成します（初期化時に 1 回実行）。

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

**updateSessionDots()**

完了ラウンド数に応じてドットの `completed` クラスを更新します。

```javascript
function updateSessionDots() {
  const dots = sessionIndicator.querySelectorAll('.session-dot');
  dots.forEach(function (dot, i) {
    dot.classList.toggle('completed', i < timer.completedRounds);
  });
}
````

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
    --font-family: 'Segoe UI', 'Hiragino Sans', 'Noto Sans JP', sans-serif;
}
````

#### 動的テーマ切替

JavaScript で `--color-current` と `--color-current-bg` を書き換えることで、リアルタイムにテーマを変更します。

---

### レイアウト

#### コンテナ

```css
.container {
    background: #fff;
    border-radius: 20px;
    padding: 40px 36px;
    max-width: 400px;
    width: 90%;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
    text-align: center;
}
````

#### タイマー表示

```css
.timer-display {
    position: relative;
    width: 220px;
    height: 220px;
    margin: 0 auto 32px;
}

.timer-text {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 3rem;
    font-weight: 700;
    color: #333;
    letter-spacing: 2px;
}
````

---

### SVG プログレスリング

```css
.progress-ring__bg {
    stroke: #eee;
}

.progress-ring__circle {
    stroke: var(--color-current);
    transition: stroke-dashoffset 0.5s linear, stroke 0.5s ease;
}
````

**JavaScript による制御**:

```javascript
const CIRCUMFERENCE = 2 * Math.PI * 100;
progressCircle.style.strokeDasharray = `${CIRCUMFERENCE}`;
progressCircle.style.strokeDashoffset = CIRCUMFERENCE * (1 - progress);
````

`stroke-dashoffset` を変更することで円形の進捗を表現します。

---

### ボタンスタイル

```css
.btn {
    border: none;
    border-radius: 12px;
    padding: 12px 32px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
}

.btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-start {
    background: var(--color-current);
    color: #fff;
    min-width: 120px;
}
````

---

### モード切替タブ

```css
.mode-tab {
    background: #f0f0f0;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 0.85rem;
    cursor: pointer;
    color: #666;
    transition: all 0.3s ease;
}

.mode-tab.active {
    background: var(--color-current);
    color: #fff;
    font-weight: 600;
}
````

---

### セッションインジケーター

```css
.session-indicator {
    display: flex;
    gap: 10px;
    justify-content: center;
}

.session-dot {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #ddd;
    transition: background 0.3s ease;
}

.session-dot.completed {
    background: var(--color-current);
}
````

---

### レスポンシブデザイン

```css
@media (max-width: 480px) {
    .container {
        padding: 28px 20px;
        border-radius: 0;
        max-width: 100%;
        width: 100%;
        min-height: 100vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .timer-text {
        font-size: 2.5rem;
    }
}
````

モバイル環境ではフルスクリーン表示に切り替わります。

---

## HTML テンプレート

### index.html 構造

```html
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ポモドーロタイマー</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <div class="container">
        <h1 class="app-title">ポモドーロタイマー</h1>
        
        <!-- モード切替タブ -->
        <div class="mode-tabs">
            <button class="mode-tab active" data-mode="WORK">作業</button>
            <button class="mode-tab" data-mode="SHORT_BREAK">短い休憩</button>
            <button class="mode-tab" data-mode="LONG_BREAK">長い休憩</button>
        </div>
        
        <!-- タイマー表示 -->
        <div class="timer-display">
            <svg class="progress-ring" viewBox="0 0 220 220">
                <circle class="progress-ring__bg" cx="110" cy="110" r="100"
                        stroke-width="8" fill="none" />
                <circle class="progress-ring__circle" cx="110" cy="110" r="100"
                        stroke-width="8" fill="none"
                        stroke-linecap="round"
                        transform="rotate(-90 110 110)" />
            </svg>
            <div class="timer-text" id="timer-text">25:00</div>
        </div>
        
        <!-- 操作ボタン -->
        <div class="controls">
            <button class="btn btn-start" id="btn-start">開始</button>
            <button class="btn btn-reset" id="btn-reset">リセット</button>
        </div>
        
        <!-- セッションインジケーター -->
        <div class="session-indicator" id="session-indicator"></div>
    </div>
    
    <!-- 設定値をJSに渡す -->
    <script>
        const APP_SETTINGS = {
            work_duration: {{ settings.work_duration }},
            short_break: {{ settings.short_break }},
            long_break: {{ settings.long_break }},
            rounds: {{ settings.rounds }}
        };
    </script>
    <script src="{{ url_for('static', filename='js/timer.js') }}"></script>
    <script src="{{ url_for('static', filename='js/ui.js') }}"></script>
</body>
</html>
````

### Jinja2 テンプレート変数

- `{{ settings.work_duration }}` - Python の config から渡された作業時間
- `{{ settings.short_break }}` - 短い休憩時間
- `{{ settings.long_break }}` - 長い休憩時間
- `{{ settings.rounds }}` - ラウンド数

---

## 将来的な拡張案

### 1. Web Notification API

モード切替時にデスクトップ通知を表示:

```javascript
timer.onModeChange = function(t) {
  if (Notification.permission === 'granted') {
    new Notification('ポモドーロタイマー', {
      body: `${PomodoroTimer.getModeLabel(t.currentMode)}を開始します`,
    });
  }
};
````

### 2. 音声通知

```javascript
const audio = new Audio('/static/audio/bell.mp3');
timer.onModeChange = function() {
  audio.play();
};
````

### 3. localStorage による設定の永続化

```javascript
function saveSettings(settings) {
  localStorage.setItem('pomodoro-settings', JSON.stringify(settings));
}

function loadSettings() {
  const saved = localStorage.getItem('pomodoro-settings');
  return saved ? JSON.parse(saved) : APP_SETTINGS;
}
````

---

## デバッグ

### ブラウザコンソールでのデバッグ

`ui.js` は IIFE で包まれているため、`timer` オブジェクトに直接アクセスできません。デバッグ用に `window.timer` を公開することも可能です:

```javascript
window.timer = timer; // デバッグ用
````

コンソールで:

```javascript
timer.remainingSeconds  // 残り秒数を確認
timer.start()           // タイマー開始
timer.pause()           // 一時停止
````

---

## まとめ

- **timer.js**: 純粋なロジック（DOM 非依存、テスト可能）
- **ui.js**: DOM 操作とイベント処理（timer.js に依存）
- **CSS Variables**: モード別テーマの動的切替
- **SVG プログレスリング**: `stroke-dashoffset` による視覚的フィードバック
- **IIFE パターン**: グローバルスコープの汚染を防止
