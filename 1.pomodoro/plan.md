# ポモドーロタイマー 段階的実装計画

## Phase 1: Flask基盤構築

**目標:** ブラウザでページが表示されること

| 機能ID | 内容 |
|---|---|
| B-5 | `requirements.txt` 作成（Flask） |
| B-2 | `config.py` — `DefaultConfig` / `TestConfig` 定義 |
| B-1 | `app.py` — `create_app()` Application Factory |
| B-3 | `routes.py` — Blueprint + `GET /` ルート |
| B-4 | `routes.py` — `GET /api/settings` + `get_settings_from_config()` |
| — | `templates/index.html` — 最小限のHTML骨格（タイトルのみ） |

**確認方法:** `python app.py` → ブラウザで `http://localhost:5000` にアクセスしてページが表示される。`/api/settings` がJSONを返す。

---

## Phase 2: タイマーUIの静的構築

**目標:** 画面にタイマーの見た目が表示されること（動作なし）

| 機能ID | 内容 |
|---|---|
| U-1 | `index.html` — `MM:SS` 形式のタイマー数字表示 |
| U-3 | `index.html` — モード表示ラベル（作業 / 短い休憩 / 長い休憩） |
| U-4 | `index.html` — 開始・一時停止・リセットボタン配置 |
| U-6 | `index.html` — セッションインジケーター（ドット表示） |
| S-1 | `style.css` — 基本レイアウト（センタリング、カード型） |
| S-3 | `style.css` — CSS変数定義（カラーテーマ） |

**確認方法:** ブラウザで見た目がモックに近い状態になっている。ボタンは押しても何も起きない。

---

## Phase 3: タイマーコアロジック

**目標:** タイマーが正しくカウントダウンし、モードが自動遷移すること

| 機能ID | 内容 |
|---|---|
| F-1 | `timer.js` — `PomodoroTimer` クラス + `setInterval` カウントダウン |
| F-2 | `timer.js` — `start()` メソッド |
| F-3 | `timer.js` — `pause()` メソッド |
| F-4 | `timer.js` — `reset()` メソッド |
| F-7 | `timer.js` — `getDisplayTime()` MM:SS変換 |
| F-5 | `timer.js` — `nextMode()` モード自動切替ロジック |
| F-6 | `timer.js` — ラウンド管理（4セット後に長い休憩） |

**確認方法:** ブラウザのコンソールで `PomodoroTimer` を手動インスタンス化し、`tick()` や `nextMode()` が正しく動作する。

---

## Phase 4: UIとロジックの接続

**目標:** ボタン操作でタイマーが動作し、画面が更新されること

| 機能ID | 内容 |
|---|---|
| U-4 | `ui.js` — ボタンクリックイベントのバインド |
| U-5 | `ui.js` — ボタン状態切替（開始↔一時停止） |
| U-1 | `ui.js` — 毎秒の画面更新（残り時間の再描画） |
| U-3 | `ui.js` — モード切替時のラベル更新 |
| U-6 | `ui.js` — セッションインジケーターの更新 |
| F-8 | `ui.js` — `/api/settings` から設定値を取得してタイマーに反映 |

**確認方法:** 開始ボタンでカウントダウン開始、一時停止で停止、リセットで初期値に戻る。作業完了後に休憩モードへ自動遷移。

---

## Phase 5: ビジュアル強化

**目標:** モックに忠実なデザインの完成

| 機能ID | 内容 |
|---|---|
| U-2 | `index.html` + `ui.js` — SVG円形プログレスバー |
| U-7 | `ui.js` + `style.css` — モード別テーマカラー切替 |
| S-2 | `style.css` — レスポンシブ対応 |
| S-4 | `style.css` — アニメーション（プログレス遷移、ホバーエフェクト） |

**確認方法:** モード切替時にカラーテーマが変わる。プログレスバーが残り時間に連動して滑らかに減少。モバイルでもレイアウトが崩れない。

---

## Phase 6: 通知機能

**目標:** セッション切替時にユーザーに通知されること

| 機能ID | 内容 |
|---|---|
| U-8 | `ui.js` — モード切替時の音声通知（ビープ音） |
| U-9 | `ui.js` — `Notification API` によるブラウザ通知 |

**確認方法:** 作業→休憩の切替時にビープ音が鳴り、デスクトップ通知が表示される。

---

## Phase 7: テスト

**目標:** バックエンド・フロントエンドのユニットテストが通ること

| 機能ID | 内容 |
|---|---|
| T-1 | `tests/conftest.py` — pytest フィクスチャ |
| T-2 | `tests/test_routes.py` — メインページテスト |
| T-3 | `tests/test_routes.py` — 設定APIテスト |
| T-4 | `tests/test_routes.py` — `get_settings_from_config()` テスト |
| T-5 | `tests/test_timer.js` — JSタイマーロジックテスト（任意） |

**確認方法:** `pytest` を実行して全テストがパスする。

---

## Phase 間の依存関係

```
Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6
                                  ↓
                               Phase 7（Phase 4完了後いつでも着手可）
```

## 各Phaseの目安作業量

| Phase | 内容 | 目安 |
|---|---|---|
| 1 | Flask基盤 | 小 |
| 2 | 静的UI | 小〜中 |
| 3 | タイマーロジック | 中 |
| 4 | UI接続 | 中 |
| 5 | ビジュアル強化 | 中 |
| 6 | 通知機能 | 小 |
| 7 | テスト | 小〜中 |
