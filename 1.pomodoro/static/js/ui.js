/**
 * UI — DOM操作・イベントバインド
 * PomodoroTimer インスタンスと画面を接続する
 */
(function () {
  'use strict';

  // --- DOM要素の参照 ---
  const timerText = document.getElementById('timer-text');
  const btnStart = document.getElementById('btn-start');
  const btnReset = document.getElementById('btn-reset');
  const sessionIndicator = document.getElementById('session-indicator');
  const modeTabs = document.querySelectorAll('.mode-tab');
  const progressCircle = document.querySelector('.progress-ring__circle');

  // --- SVGプログレスリングの設定 ---
  const RADIUS = 100;
  const CIRCUMFERENCE = 2 * Math.PI * RADIUS;
  progressCircle.style.strokeDasharray = `${CIRCUMFERENCE}`;
  progressCircle.style.strokeDashoffset = '0';

  // --- タイマー初期化 ---
  const timer = new PomodoroTimer(APP_SETTINGS);

  // --- コールバック登録 ---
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

  // --- 初期描画 ---
  timerText.textContent = timer.getDisplayTime();
  createSessionDots();
  updateTheme(timer.currentMode);

  // --- イベント: 開始/一時停止ボタン ---
  btnStart.addEventListener('click', function () {
    if (timer.isRunning) {
      timer.pause();
    } else {
      timer.start();
    }
    updateStartButton();
  });

  // --- イベント: リセットボタン ---
  btnReset.addEventListener('click', function () {
    timer.reset();
    updateStartButton();
  });

  // --- イベント: モードタブ切替 ---
  modeTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      const mode = this.dataset.mode;
      timer.switchMode(mode);
      updateActiveModeTab(mode);
      updateStartButton();
    });
  });

  // --- UI更新ヘルパー ---

  /** 開始/一時停止ボタンのラベル切替 */
  function updateStartButton() {
    btnStart.textContent = timer.isRunning ? '一時停止' : '開始';
  }

  /** プログレスリングの更新 */
  function updateProgress(progress) {
    const offset = CIRCUMFERENCE * (1 - progress);
    progressCircle.style.strokeDashoffset = offset;
  }

  /** モードタブのactive切替 */
  function updateActiveModeTab(mode) {
    modeTabs.forEach(function (tab) {
      tab.classList.toggle('active', tab.dataset.mode === mode);
    });
  }

  /** テーマカラー切替 */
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

  /** セッションドットを生成 */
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

  /** セッションドットの状態を更新 */
  function updateSessionDots() {
    const dots = sessionIndicator.querySelectorAll('.session-dot');
    dots.forEach(function (dot, i) {
      dot.classList.toggle('completed', i < timer.completedRounds);
    });
  }
})();
